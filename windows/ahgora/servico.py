"""As regras do processo: pesquisar, criar, trocar, coletivo, arquivar teste.

A página web (app.py) só chama estas funções e mostra o resultado.
"""
import logging
import re
import threading
import time
from concurrent.futures import ThreadPoolExecutor

from . import config, mensagens
from .busca import buscar, dispositivos_de, limpar_texto_busca, nomes_possiveis, normalizar
from .cliente import ClienteAhgora, ErroAhgora, RespostaInesperada, SessaoExpirada

log = logging.getLogger("ponto")

_trava = threading.Lock()   # impede duas criações ao mesmo tempo (clique duplo)
_criados_agora = {}         # chave anti-duplicado -> horário da última criação
_testes_criados = set()     # identities criadas em modo teste (só essas podem ser arquivadas aqui)
JANELA_ANTI_DUPLICADO = 180  # segundos
MAX_COLETIVO = 300
MAX_LINHAS_COLADAS = 200


# ------------------------------------------------------- velocidade (cache)
# Cada thread tem o seu cliente HTTP (conexão reaproveitada = mais rápido).
# Se o login for refeito (state.json muda), o cliente é recriado sozinho.
_local = threading.local()
CACHE_SEGUNDOS = 120
_cache = {"funcionarios": None, "dispositivos": None, "quando": 0.0}
_trava_cache = threading.Lock()
_pool = ThreadPoolExecutor(max_workers=12)


def _cli():
    try:
        marca = config.ARQ_SESSAO.stat().st_mtime
    except OSError:
        marca = None
    c = getattr(_local, "cliente", None)
    if c is None or getattr(c, "_marca", "x") != marca:
        c = ClienteAhgora()
        c._marca = marca
        _local.cliente = c
    return c


def invalidar_cache():
    with _trava_cache:
        _cache["quando"] = 0.0
        _cache_det.clear()


SENHA_SEGUNDOS = 180
MAX_SENHAS_POR_BUSCA = 6
_cache_senha = {}   # matrícula -> (quando, {"senha": situação, "email": ...}). Nunca a senha em si.


def _ficha_basica(matricula, forcar=False):
    """Situação da senha e e-mail (só memória). Erro aqui nunca atrapalha a busca."""
    guardado = _cache_senha.get(matricula)
    if guardado and not forcar and time.time() - guardado[0] < SENHA_SEGUNDOS:
        return guardado[1]
    try:
        dados = _ficha.dados_basicos(_cli(), matricula)
    except Exception as erro:  # noqa: BLE001 - qualquer falha: mensagem sai como sempre saiu
        log.warning("ficha: não consegui ler senha/e-mail (%s)", type(erro).__name__)
        return {"senha": None, "email": None}
    _cache_senha[matricula] = (time.time(), dados)
    return dados


def _senha(matricula, forcar=False):
    return _ficha_basica(matricula, forcar)["senha"]


def _listas(forcar=False):
    """Funcionários e dispositivos. Usa a cópia na memória por até 2 minutos;
    forcar=True sempre baixa de novo (usado antes de criar/trocar/alterar)."""
    with _trava_cache:
        fresco = time.time() - _cache["quando"] < CACHE_SEGUNDOS
        if not forcar and fresco and _cache["funcionarios"] is not None:
            return _cache["funcionarios"], _cache["dispositivos"]
        try:
            f1 = _pool.submit(lambda: _cli().listar_funcionarios())
            f2 = _pool.submit(lambda: _cli().listar_dispositivos())
            funcionarios, dispositivos = f1.result(), f2.result()
        except SessaoExpirada:
            _cache.update(funcionarios=None, dispositivos=None, quando=0.0)
            raise
        _cache.update(funcionarios=funcionarios, dispositivos=dispositivos, quando=time.time())
        return funcionarios, dispositivos


DETALHE_SEGUNDOS = 60
_cache_det = {}   # identity -> (quando, detalhes); limpo em toda criação/troca/ajuste


def _detalhes(identities, forcar=False):
    """Detalhes de vários dispositivos ao mesmo tempo. {identity: detalhes}
    Repetiu a busca em menos de 1 minuto? Usa o que já foi consultado
    (criar/trocar/corrigir limpam isso antes de conferir qualquer coisa)."""
    identities = list(dict.fromkeys(i for i in identities if i))
    prontos = {}
    if not forcar:
        limite = time.time() - DETALHE_SEGUNDOS
        for i in identities:
            guardado = _cache_det.get(i)
            if guardado and guardado[0] > limite:
                prontos[i] = guardado[1]
    faltam = [i for i in identities if i not in prontos]
    for i, d in zip(faltam, _pool.map(lambda i: _cli().obter_dispositivo(i), faltam)):
        _cache_det[i] = (time.time(), d)
        prontos[i] = d
    return {i: prontos[i] for i in identities}


def aquecer():
    """Chamado quando a janela abre: já conecta e deixa as listas prontas."""
    funcionarios, dispositivos = _listas()
    return {"funcionarios": len(funcionarios), "dispositivos": len(dispositivos)}


# --------------------------------------------------------------- consultas
def dispositivos_confirmados(cliente, f, dispositivos, detalhes=None):
    """Dispositivos que são MESMO dessa pessoa e NÃO estão arquivados.

    Para cada candidato (achado pelo nome/matrícula na lista), abre os detalhes
    no Ahgora e confere:
      - deleted (arquivado)          -> ignora
      - employees sem essa matrícula -> é de outra pessoa (homônimo) -> ignora
      - employees vazio              -> não dá pra saber: mantém (melhor avisar
                                        a mais do que criar duplicado)
    """
    candidatos = dispositivos_de(f, dispositivos)
    if any(not d.identity for d in candidatos):
        raise RespostaInesperada("Um dispositivo da lista veio sem identificador.")
    if detalhes is None:
        detalhes = _detalhes(d.identity for d in candidatos)
    confirmados = []
    for d in candidatos:
        reg = detalhes[d.identity]
        if reg.get("deleted") is True:
            continue
        vinculados = [str(x).strip() for x in (reg.get("employees") or [])]
        if vinculados and f.matricula not in vinculados:
            continue
        confirmados.append({"disp": d, "chave": str(reg.get("activationKey") or d.chave or ""),
                            "employees": vinculados, "iphone_ok": iphone_ajustado(reg)})
    return confirmados


AJUSTE_IPHONE = {"only_with_location": "1", "auto_timezone": "0"}


def iphone_ajustado(reg):
    """Geolocalização ligada e data/hora/fuso automáticos desligados."""
    return reg.get("only_with_location") is True and reg.get("auto_timezone") is False


def _pessoa(f, dispositivos, exato, detalhes, senha=None, email=None):
    existentes = []
    for item in dispositivos_confirmados(None, f, dispositivos, detalhes):
        d, chave = item["disp"], item["chave"]
        existentes.append({
            "rotulo": d.rotulo, "status": d.status, "cadastro": d.data_cadastro,
            "ativacao": d.data_ativacao if d.data_ativacao not in ("", "-") else "",
            "chave": chave,
            "compartilhado": len(item["employees"]) > 1,
            "identity": d.identity,
            "iphone_ok": item["iphone_ok"],
            "mensagem": mensagens.dispositivo_criado(f.matricula, chave, senha) if chave else "",
        })
    return {"nome": f.nome, "matricula": f.matricula, "exato": exato, "dispositivos": existentes,
            "senha": senha, "email": email}


_PARTICULAS = {"da", "de", "do", "das", "dos", "e", "di", "du"}


def _palavras_de_verdade(nome):
    """'Maria de' -> ['maria'] (o 'de' não conta como sobrenome)."""
    return [p for p in normalizar(limpar_texto_busca(nome)).split() if p.lower() not in _PARTICULAS]


def _exigir_nome_completo(nome):
    if len(_palavras_de_verdade(nome)) < 2:
        raise ErroAhgora("Digite o nome completo (nome e pelo menos um sobrenome; \"de\", \"da\"... não contam).")


def _procurar_em_funcionarios(nome, ja_liberados):
    """Quem não aparece na lista de dispositivos pode estar na aba Funcionários
    (ex.: My Ahgora desligado). Procura lá antes de mandar para o RH."""
    cliente = _cli()
    palavras = _palavras_de_verdade(nome)
    digitado = " ".join(limpar_texto_busca(nome).split())
    tentativas = [digitado, " ".join(normalizar(digitado).split()), max(palavras, key=len)]
    vistos = {}
    for texto in tentativas:
        for f in cliente.buscar_em_funcionarios(texto):
            vistos.setdefault(f.matricula, f)
        if vistos:
            break
    exatos, parecidos = buscar(nome, list(vistos.values()))
    mats = {f.matricula for f in ja_liberados}
    return [f for f in exatos if f.matricula not in mats], [f for f in parecidos if f.matricula not in mats]


def _pessoa_sem_app(f, exato):
    return {"nome": f.nome, "matricula": f.matricula, "exato": exato, "dispositivos": [], "sem_app": True}


def pesquisar(nome, atualizar=False):
    _exigir_nome_completo(nome)
    inicio = time.time()
    funcionarios, dispositivos = _listas(forcar=atualizar)
    exatos, parecidos = buscar(nome, funcionarios)

    if not exatos and not parecidos:
        ex2, par2 = _procurar_em_funcionarios(nome, funcionarios)
        if ex2 or par2:
            log.info("busca: achado só em Funcionários (sem liberação para dispositivo) (%.1fs)", time.time() - inicio)
            pessoas = [_pessoa_sem_app(f, True) for f in ex2] + [_pessoa_sem_app(f, False) for f in par2]
            return {"situacao": "unico" if len(ex2) == 1 and not par2 else "opcoes", "pessoas": pessoas}
        log.info("busca: nada encontrado (%.1fs)", time.time() - inicio)
        return {"situacao": "nao_encontrado", "mensagem": mensagens.nao_encontrado()}

    # senha (padrão ou já trocada) e e-mail, lidos da ficha: correm AO MESMO TEMPO que os detalhes
    lidos = (exatos + parecidos)[:MAX_SENHAS_POR_BUSCA]
    fichas = {f.matricula: _pool.submit(_ficha_basica, f.matricula, atualizar) for f in lidos}
    # detalhes de TODOS os candidatos de uma vez, em paralelo
    todos = [d.identity for f in exatos + parecidos for d in dispositivos_de(f, dispositivos)]
    detalhes = _detalhes(todos, forcar=atualizar)
    basico = {m: fut.result() for m, fut in fichas.items()}
    vazio = {"senha": None, "email": None}
    pessoas = ([_pessoa(f, dispositivos, True, detalhes, **basico.get(f.matricula, vazio)) for f in exatos]
               + [_pessoa(f, dispositivos, False, detalhes, **basico.get(f.matricula, vazio)) for f in parecidos])
    log.info("busca: %d exato(s), %d parecido(s) (%.1fs)", len(exatos), len(parecidos), time.time() - inicio)
    situacao = "unico" if len(exatos) == 1 and not parecidos else "opcoes"
    return {"situacao": situacao, "pessoas": pessoas}


def resolver_nomes(nomes):
    """Para o coletivo: acha cada nome da lista colada (sem olhar dispositivos)."""
    linhas = [" ".join(str(n).split()) for n in nomes if str(n).strip()]
    if not linhas:
        raise ErroAhgora("Cole pelo menos um nome.")
    if len(linhas) > MAX_LINHAS_COLADAS:
        raise ErroAhgora(f"São muitos nomes de uma vez (máximo {MAX_LINHAS_COLADAS}).")
    funcionarios, _ = _listas()
    itens = []
    for texto in linhas:
        if len(_palavras_de_verdade(texto)) < 2:
            itens.append({"texto": texto, "situacao": "incompleto", "pessoas": []})
            continue
        exatos, parecidos = buscar(texto, funcionarios)
        pessoas = ([{"nome": f.nome, "matricula": f.matricula, "exato": True} for f in exatos]
                   + [{"nome": f.nome, "matricula": f.matricula, "exato": False} for f in parecidos])
        if not pessoas:
            situacao = "nao_encontrado"
        elif len(exatos) == 1 and not parecidos:
            situacao = "unico"
        else:
            situacao = "opcoes"
        itens.append({"texto": texto, "situacao": situacao, "pessoas": pessoas})
    log.info("lista colada: %d linha(s)", len(itens))
    return {"itens": itens}


def locais():
    return {"locais": _cli().obter_locais()}


# ---------------------------------------------------------------- criação
def _conferir_criacao(cliente, identity, nome_disp, matriculas, chave_resposta):
    """Lê o dispositivo de volta. Só devolve a chave se TUDO bater."""
    aviso = ("O dispositivo FOI criado, mas não consegui confirmar os dados dele. "
             "NÃO envie mensagem: confira em 'Dispositivos online'.")
    try:
        reg = cliente.obter_dispositivo(identity)
    except ErroAhgora as erro:
        log.error("falha ao confirmar dispositivo %s: %s", identity, erro)
        raise ErroAhgora(aviso) from erro
    chave = str(reg.get("activationKey") or "")
    vinculados = {str(x).strip() for x in (reg.get("employees") or [])}
    problemas = []
    if not re.fullmatch(r"[A-Za-z0-9]{4,16}", chave):
        problemas.append("chave")
    if not set(matriculas) <= vinculados:
        problemas.append("colaboradores")
    if str(reg.get("name", "")).strip() != nome_disp:
        problemas.append("nome")
    if reg.get("deleted"):
        problemas.append("arquivado")
    if problemas:
        log.error("dispositivo %s não confere: %s", identity, ",".join(problemas))
        raise ErroAhgora(aviso)
    if chave_resposta and chave_resposta != chave:
        log.warning("hash da resposta difere da activationKey (usando activationKey)")
    return chave


def _anti_duplicado(chave):
    ultimo = _criados_agora.get(chave)
    if ultimo and time.time() - ultimo < JANELA_ANTI_DUPLICADO and not config.MODO_TESTE:
        raise ErroAhgora("Acabei de criar esse dispositivo. Não vou criar outro: "
                         "confira em 'Dispositivos online'.")


def _com_trava(funcao):
    def envolvida(*args, **kwargs):
        if not _trava.acquire(blocking=False):
            raise ErroAhgora("Já tem uma criação em andamento. Espere terminar.")
        try:
            return funcao(*args, **kwargs)
        finally:
            _trava.release()
    return envolvida


@_com_trava
def criar(matricula, substituir=False):
    """Cria o dispositivo individual.

    substituir=True: a pessoa já tem dispositivo com problema. ARQUIVA o(s)
    antigo(s) primeiro e DEPOIS cria o novo (assim não dá conflito de nome).
    Dispositivo antigo com outros colaboradores (coletivo) nunca é arquivado aqui.
    Se arquivar o antigo falhar, nada é criado. Se criar o novo falhar depois de
    arquivar, o erro avisa claramente para criar de novo.
    """
    matricula = str(matricula).strip()
    _anti_duplicado(("individual", matricula))

    cliente = _cli()
    # Confere tudo DE NOVO na hora de criar (nunca usa a cópia da memória aqui)
    funcionarios, dispositivos = _listas(forcar=True)
    invalidar_cache()  # o que vier depois desta ação precisa ser baixado de novo
    f = next((x for x in funcionarios if x.matricula == matricula), None)
    if f is None:
        raise ErroAhgora("Essa matrícula não foi encontrada no Ahgora. Nada foi criado.")
    antigos = dispositivos_confirmados(cliente, f, dispositivos)

    if antigos and not substituir and not config.MODO_TESTE:
        raise ErroAhgora("Essa pessoa já tem dispositivo. Não criei outro "
                         "(use 'Trocar' se ele estiver com problema).")
    if substituir and not antigos:
        raise ErroAhgora("Não encontrei mais o dispositivo antigo. Nada foi feito: pesquise de novo.")

    # 1) arquiva o(s) antigo(s)
    arquivados, avisos = [], []
    if substituir:
        for item in antigos:
            d = item["disp"]
            if config.MODO_TESTE:
                avisos.append(f'Modo teste: o antigo "{d.rotulo}" NÃO foi arquivado.')
                continue
            if len(item["employees"]) > 1:
                avisos.append(f'"{d.rotulo}" tem outros colaboradores (é coletivo): não arquivei.')
                continue
            try:
                cliente.arquivar_dispositivo(d.identity)
            except ErroAhgora as erro:
                log.error("falha ao arquivar antigo %s: %s", d.identity, erro)
                feitos = f" Já arquivados: {', '.join(arquivados)}." if arquivados else ""
                raise ErroAhgora(f'Não consegui arquivar "{d.rotulo}", então não criei o novo.{feitos}') from erro
            arquivados.append(d.rotulo)
            log.info("dispositivo antigo arquivado: identity=%s", d.identity)

    # 2) cria o novo
    nome_disp = config.NOME_DISPOSITIVO_TESTE if config.MODO_TESTE else f.nome
    try:
        chave_resposta, identity = cliente.criar_dispositivo(nome_disp, [f.matricula], cliente.obter_cnpj())
    except ErroAhgora as erro:
        if arquivados:
            raise ErroAhgora(f"ATENÇÃO: o antigo foi arquivado, mas o Ahgora não criou o novo ({erro}) "
                             "Clique em 'Novo dispositivo' para tentar de novo.") from erro
        raise
    _criados_agora[("individual", matricula)] = time.time()
    if config.MODO_TESTE:
        _testes_criados.add(identity)
    log.info("dispositivo criado: identity=%s modo_teste=%s substituir=%s",
             identity, config.MODO_TESTE, substituir)

    # 3) confere lendo de volta
    chave = _conferir_criacao(cliente, identity, nome_disp, [f.matricula], chave_resposta)

    senha = _senha(f.matricula, forcar=True)
    return {
        "nome": f.nome, "matricula": f.matricula, "chave": chave, "senha": senha,
        "mensagem": mensagens.dispositivo_criado(f.matricula, chave, senha),
        "modo_teste": config.MODO_TESTE,
        "identity": identity if config.MODO_TESTE else None,
        "arquivados": arquivados, "avisos": avisos,
    }


@_com_trava
def criar_coletivo(nome, matriculas):
    """Um dispositivo (ex.: celular da CEI) com vários servidores autorizados."""
    nome = " ".join(str(nome).split())
    if len(nome) < 3:
        raise ErroAhgora("Dê um nome ao dispositivo (ex.: CEI PADRE AUGUSTINHO).")
    mats = list(dict.fromkeys(str(m).strip() for m in matriculas if str(m).strip()))
    if not mats:
        raise ErroAhgora("Adicione pelo menos um servidor.")
    if len(mats) > MAX_COLETIVO:
        raise ErroAhgora(f"Máximo de {MAX_COLETIVO} servidores por dispositivo.")
    _anti_duplicado(("coletivo", normalizar(nome)))

    cliente = _cli()
    funcionarios, dispositivos = _listas(forcar=True)
    invalidar_cache()
    mapa = {f.matricula: f for f in funcionarios}
    faltando = [m for m in mats if m not in mapa]
    if faltando:
        raise ErroAhgora(f"{len(faltando)} servidor(es) da lista não existem mais no Ahgora. "
                         "Nada foi criado.")

    nome_disp = config.NOME_DISPOSITIVO_TESTE if config.MODO_TESTE else nome
    if not config.MODO_TESTE:
        alvo = normalizar(nome)
        for d in dispositivos:
            if alvo in nomes_possiveis(d.nome) and not cliente.obter_dispositivo(d.identity).get("deleted"):
                raise ErroAhgora(f'Já existe um dispositivo ativo chamado "{d.rotulo}". '
                                 "Use outro nome (ex.: acrescente o turno) ou arquive o antigo.")

    chave_resposta, identity = cliente.criar_dispositivo(nome_disp, mats, cliente.obter_cnpj())
    _criados_agora[("coletivo", normalizar(nome))] = time.time()
    if config.MODO_TESTE:
        _testes_criados.add(identity)
    log.info("dispositivo coletivo criado: identity=%s pessoas=%d modo_teste=%s",
             identity, len(mats), config.MODO_TESTE)

    chave = _conferir_criacao(cliente, identity, nome_disp, mats, chave_resposta)
    pessoas = [mapa[m] for m in mats]
    return {
        "nome_dispositivo": nome_disp, "chave": chave, "quantidade": len(mats),
        "mensagem": mensagens.dispositivo_coletivo(nome_disp, chave, pessoas),
        "modo_teste": config.MODO_TESTE,
        "identity": identity if config.MODO_TESTE else None,
    }


# ------------------------------------------------- editar coletivo existente
# Palavras que costumam aparecer no nome de dispositivo de LOCAL (não de pessoa).
# palavra (sem acento, maiúscula) -> grupo mostrado na tela
PALAVRAS_LOCAL = {
    "CEI": "CEI", "CMEI": "CEI",
    "CRECHE": "Creche", "BERCARIO": "Creche",
    "ESCOLA": "Escola", "EMEF": "Escola", "EMEI": "Escola", "EEB": "Escola", "EEF": "Escola",
    "EMEB": "Escola", "COLEGIO": "Escola", "CEJA": "Escola", "APAE": "Escola",
    "UBS": "Saúde", "USF": "Saúde", "ESF": "Saúde", "PSF": "Saúde", "UPA": "Saúde",
    "HOSPITAL": "Saúde", "SAMU": "Saúde", "CAPS": "Saúde", "POLICLINICA": "Saúde", "CLINICA": "Saúde",
    "FARMACIA": "Saúde", "SAUDE": "Saúde", "VIGILANCIA": "Saúde",
    "CRAS": "Assistência", "CREAS": "Assistência", "CONSELHO": "Assistência", "ABRIGO": "Assistência",
    "CENTRO": "Centro", "SECRETARIA": "Secretaria", "PREFEITURA": "Secretaria", "DEPARTAMENTO": "Secretaria",
    "SETOR": "Secretaria", "DIRETORIA": "Secretaria", "GABINETE": "Secretaria", "ALMOXARIFADO": "Secretaria",
    "GARAGEM": "Obras", "OBRAS": "Obras", "OFICINA": "Obras", "USINA": "Obras",
    "CEMITERIO": "Obras", "AEROPORTO": "Obras", "RODOVIARIA": "Obras",
    "BIBLIOTECA": "Cultura e esporte", "GINASIO": "Cultura e esporte", "MUSEU": "Cultura e esporte",
    "TEATRO": "Cultura e esporte", "ESTADIO": "Cultura e esporte",
    "DEFESA": "Segurança", "BOMBEIROS": "Segurança",
    "RUA": "Rua / bairro", "AVENIDA": "Rua / bairro", "BAIRRO": "Rua / bairro",
    "LOTEAMENTO": "Rua / bairro", "DISTRITO": "Rua / bairro",
    "TABLET": "Aparelho", "CELULAR": "Aparelho", "NOTEBOOK": "Aparelho", "COMPUTADOR": "Aparelho",
    "TOTEM": "Aparelho", "COLETIVO": "Aparelho",
}
# Fora de propósito: Vila, Jardim, Praça, Parque, Guarda... também são nome/sobrenome de gente.
MAX_CONTAR = 40


def _grupo_local(nome):
    """Grupo do local pela 1ª palavra de local INTEIRA no nome; None = não parece local."""
    for palavra in normalizar(nome).split():
        if palavra in PALAVRAS_LOCAL:
            return PALAVRAS_LOCAL[palavra]
    return None


def coletivo_locais(atualizar=False):
    """Dispositivos de LOCAL (CEI, escola, tablet...), não os de uma pessoa só.
    Vem direto do Ahgora: todo computador vê a mesma lista. Só leitura, sem detalhes
    (a quantidade de servidores vem depois, aos poucos, por coletivo_contar)."""
    funcionarios, dispositivos = _listas(forcar=atualizar)
    nomes_de_pessoas = {normalizar(f.nome) for f in funcionarios}
    locais = []
    for d in dispositivos:
        if not d.identity or d.matricula:          # "123 - FULANO" = dispositivo de pessoa
            continue
        grupo = _grupo_local(d.rotulo)
        if grupo is None:                          # sem palavra de local: é de pessoa (ou não dá pra saber)
            continue
        if any(normalizar(n) in nomes_de_pessoas for n in nomes_possiveis(d.nome)):
            continue                               # nome de servidor = dispositivo individual
        locais.append({"identity": d.identity, "nome": " ".join(d.rotulo.split()), "grupo": grupo})
    locais.sort(key=lambda x: normalizar(x["nome"]))
    log.info("coletivo: %d local(is) listado(s)", len(locais))
    return {"locais": locais}


def coletivo_contar(identities):
    """Quantos servidores cada local tem (e se está arquivado). Só leitura."""
    ids = [str(i).strip() for i in identities][:MAX_CONTAR]
    if any(not re.fullmatch(r"[0-9a-zA-Z]{1,64}", i) for i in ids):
        raise ErroAhgora("Dispositivo inválido.")
    detalhes = _detalhes(ids)
    return {"contagem": {i: {"qtd": len(r.get("employees") or []), "arquivado": r.get("deleted") is True}
                         for i, r in detalhes.items()}}


def coletivo_abrir(identity):
    """Lê o local AGORA (sem cópia da memória) para editar."""
    identity = str(identity).strip()
    if not re.fullmatch(r"[0-9a-zA-Z]{1,64}", identity):
        raise ErroAhgora("Dispositivo inválido.")
    funcionarios, _ = _listas()
    reg = _detalhes([identity], forcar=True)[identity]
    if reg.get("deleted"):
        raise ErroAhgora("Esse dispositivo está arquivado no Ahgora.")
    nomes = {f.matricula: f.nome for f in funcionarios}
    mats = [str(x).strip() for x in (reg.get("employees") or []) if str(x).strip()]
    return {"identity": identity, "nome": str(reg.get("name") or ""),
            "chave": str(reg.get("activationKey") or ""),
            "pessoas": [{"matricula": m, "nome": nomes.get(m, ""), "fora": m not in nomes} for m in mats]}


def nomes_para_sugestao():
    """Nomes e matrículas dos liberados, para as sugestões enquanto digita.
    Vai só para a tela (memória do navegador); nada é gravado em arquivo."""
    funcionarios, _ = _listas()
    return {"pessoas": [[f.nome, f.matricula] for f in funcionarios]}


@_com_trava
def coletivo_salvar(identity, matriculas, originais):
    """Troca QUEM está num dispositivo coletivo que já existe. Nome, chave e todas as
    outras opções ficam iguais (quem já usa o celular não precisa reativar).

    `originais` = a lista que a tela mostrou. Se no Ahgora estiver diferente (alguém
    mexeu nesse meio-tempo), não salva nada."""
    identity = str(identity).strip()
    if not re.fullmatch(r"[0-9a-zA-Z]{1,64}", identity):
        raise ErroAhgora("Dispositivo inválido.")
    mats = list(dict.fromkeys(str(m).strip() for m in matriculas if str(m).strip()))
    if not mats:
        raise ErroAhgora("O dispositivo precisa de pelo menos um servidor. "
                         "Para tirar todo mundo, arquive o dispositivo direto no Ahgora.")
    if len(mats) > MAX_COLETIVO:
        raise ErroAhgora(f"Máximo de {MAX_COLETIVO} servidores por dispositivo.")
    if config.MODO_TESTE and identity not in _testes_criados:
        raise ErroAhgora("No modo teste só dá para editar o coletivo de TESTE criado agora. Nada foi alterado.")

    cliente = _cli()
    funcionarios, _ = _listas(forcar=True)
    invalidar_cache()
    reg = cliente.obter_dispositivo(identity)
    if reg.get("deleted"):
        raise ErroAhgora("Esse dispositivo está arquivado. Nada foi alterado.")
    antes = [str(x).strip() for x in (reg.get("employees") or [])]
    if set(antes) != {str(m).strip() for m in originais}:
        raise ErroAhgora("Esse dispositivo mudou no Ahgora desde que você abriu. "
                         "Nada foi alterado: clique em Editar de novo para ver como está agora.")
    liberados = {f.matricula for f in funcionarios}
    entram = [m for m in mats if m not in antes]
    saem = [m for m in antes if m not in mats]
    if not entram and not saem:
        raise ErroAhgora("Nada mudou na lista.")
    if any(m not in liberados for m in entram):
        raise ErroAhgora("Alguém da lista nova não está liberado no Ahgora. Nada foi alterado.")

    cliente.editar_dispositivo(reg, {"employees": mats})
    log.info("coletivo editado: identity=%s entram=%d saem=%d", identity, len(entram), len(saem))

    depois = cliente.obter_dispositivo(identity)
    confere = ({str(x).strip() for x in (depois.get("employees") or [])} == set(mats)
               and str(depois.get("activationKey")) == str(reg.get("activationKey"))
               and depois.get("name") == reg.get("name") and not depois.get("deleted"))
    if not confere:
        log.error("coletivo editado não confere: identity=%s", identity)
        raise ErroAhgora("O Ahgora aceitou, mas não consegui confirmar a lista nova. "
                         "NÃO envie mensagem: confira o dispositivo no Ahgora.")
    mapa = {f.matricula: f for f in funcionarios}
    pessoas = [mapa[m] for m in mats if m in mapa]
    nome_disp, chave = str(reg.get("name")), str(reg.get("activationKey") or "")
    return {
        "nome_dispositivo": nome_disp, "chave": chave, "quantidade": len(mats),
        "entraram": len(entram), "sairam": len(saem), "editado": True,
        "mensagem": mensagens.dispositivo_coletivo(nome_disp, chave, pessoas) if chave and pessoas else "",
        "modo_teste": config.MODO_TESTE,
        "identity": identity if config.MODO_TESTE else None,
    }


@_com_trava
def corrigir_iphone(identity, matricula):
    """Liga 'Com geolocalização no dispositivo' e desliga 'Com data, hora e fuso
    automáticos'. Todo o resto do dispositivo fica como está."""
    identity, matricula = str(identity).strip(), str(matricula).strip()
    if not re.fullmatch(r"[0-9a-fA-F]{16,64}", identity):
        raise ErroAhgora("Dispositivo inválido.")
    cliente = _cli()
    invalidar_cache()
    reg = cliente.obter_dispositivo(identity)
    if reg.get("deleted"):
        raise ErroAhgora("Esse dispositivo está arquivado. Pesquise de novo.")
    if matricula not in [str(x).strip() for x in (reg.get("employees") or [])]:
        raise ErroAhgora("Esse dispositivo não é dessa pessoa. Nada foi alterado.")
    if iphone_ajustado(reg):
        return {"ja_estava": True}

    cliente.editar_dispositivo(reg, AJUSTE_IPHONE)
    log.info("ajuste de iPhone aplicado: identity=%s", identity)

    depois = cliente.obter_dispositivo(identity)
    mudou_outra_coisa = (str(depois.get("activationKey")) != str(reg.get("activationKey"))
                         or depois.get("name") != reg.get("name")
                         or sorted(map(str, depois.get("employees") or [])) != sorted(map(str, reg.get("employees") or [])))
    if not iphone_ajustado(depois) or mudou_outra_coisa:
        log.error("ajuste de iPhone não confere: identity=%s", identity)
        raise ErroAhgora("O Ahgora aceitou, mas não consegui confirmar o ajuste. Confira o dispositivo no Ahgora.")
    return {"ja_estava": False}


def arquivar_teste(identity):
    if not config.MODO_TESTE or identity not in _testes_criados:
        raise ErroAhgora("Só posso arquivar aqui o dispositivo de TESTE criado nesta sessão.")
    _cli().arquivar_dispositivo(identity)
    invalidar_cache()
    _testes_criados.discard(identity)
    log.info("dispositivo de teste arquivado: identity=%s", identity)
    return {"arquivado": True}


# ======================= FACE, SENHA E MY AHGORA =======================
from . import ficha as _ficha  # noqa: E402


def face_ver(matricula):
    return _ficha.ver_face(_cli(), matricula)


@_com_trava
def face_resetar(matricula):
    cliente = _cli()
    _ficha.resetar_face(cliente, matricula)
    log.info("face: pedido de novo cadastro enviado")
    try:
        confirmado = bool(_ficha.ver_face(cliente, matricula).get("novo_cadastro"))
    except ErroAhgora:
        confirmado = False
    return {"confirmado": confirmado}


def url_da_ficha(matricula):
    """Link real do botão 'Editar' dessa pessoa no Ahgora (para abrir no navegador)."""
    return {"url": _ficha._url_da_ficha(_cli(), _ficha._matricula_ok(matricula))}
