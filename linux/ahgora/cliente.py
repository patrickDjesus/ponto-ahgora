"""Conversa com o Ahgora usando as rotas internas do site, via `requests`.

Como funciona: o navegador logado guardou os cookies em sessao/state.json.
Aqui a gente carrega esses cookies numa `requests.Session` e chama as mesmas
URLs que a página chama. Pro servidor, parece o seu navegador.

Regra de ouro: se QUALQUER coisa vier diferente do esperado, levantamos um
erro. Nunca "chutamos" um resultado (ex.: dizer que alguém não existe porque
a lista veio vazia por causa de sessão expirada).
"""
import json
import os
import threading
import logging
import re
from dataclasses import dataclass
from html import unescape

import requests

from . import config

UA_PADRAO = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
             "(KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36")


log = logging.getLogger("ponto")


ERROS_CONHECIDOS = {
    "uniqueName": "Já existe um dispositivo ativo com esse nome",
}


def _motivo_do_ahgora(resp):
    """Pega a mensagem de erro que o Ahgora mandou (se mandou), em texto curto."""
    if not isinstance(resp, dict):
        return ""
    tipo = resp.get("errorType")
    if tipo:
        return ERROS_CONHECIDOS.get(str(tipo), f"erro do tipo '{tipo}'")
    for campo in ("message", "msg", "mensagem", "error", "erro", "errors", "detail", "reason"):
        valor = resp.get(campo)
        if valor and not isinstance(valor, bool):
            texto = valor if isinstance(valor, str) else json.dumps(valor, ensure_ascii=False)
            return re.sub(r"<[^>]+>", "", texto).strip()[:300]
    return ""


_TRAVA_SESSAO = threading.Lock()   # um de cada vez no state.json


class ErroAhgora(Exception):
    """Erro genérico ao falar com o Ahgora. A mensagem nunca leva dado pessoal."""


class SessaoExpirada(ErroAhgora):
    pass


class RespostaInesperada(ErroAhgora):
    pass


@dataclass
class Funcionario:
    nome: str
    matricula: str


@dataclass
class Dispositivo:
    rotulo: str            # texto da 1ª coluna: "MATRÍCULA - NOME (NUM)"
    nome: str              # só o NOME, tirado do rótulo
    matricula: str         # o número ANTES do traço ("" se não tiver)
    status: str
    data_cadastro: str
    data_ativacao: str
    chave: str
    identity: str
    tipo: str


def _sem_html(texto):
    return unescape(re.sub(r"<[^>]+>", "", texto or "")).strip()


def _quebrar_rotulo(rotulo):
    """'1202630732 - MARCOS DA SILVA (124539)' -> ('MARCOS DA SILVA', '1202630732')

    O número antes do traço é a matrícula (pode ter qualquer tamanho, ex.: 1234).
    """
    m = re.match(r"^\s*(\d+)\s*-\s*", rotulo)
    matricula = m.group(1) if m else ""
    nome = rotulo[m.end():] if m else rotulo           # tira "MATRÍCULA - " do começo
    nome = re.sub(r"\s*\(\s*\d+\s*\)\s*$", "", nome)  # tira "(NUM)" do fim
    return nome.strip(), matricula


class ClienteAhgora:
    def __init__(self):
        if not config.ARQ_SESSAO.exists():
            raise SessaoExpirada("Nenhuma sessão salva. Clique em 'Entrar no Ahgora'.")
        estado = json.loads(config.ARQ_SESSAO.read_text(encoding="utf-8"))

        self.http = requests.Session()
        for c in estado.get("cookies", []):
            self.http.cookies.set(c["name"], c["value"],
                                  domain=c.get("domain", ""), path=c.get("path", "/"))

        ua = (config.ARQ_USER_AGENT.read_text(encoding="utf-8").strip()
              if config.ARQ_USER_AGENT.exists() else UA_PADRAO)
        self.http.headers.update({
            "User-Agent": ua,
            "Accept": "application/json, text/plain, */*",
            "Accept-Language": "pt-BR,pt;q=0.9",
            "Referer": f"{config.URL_BASE}/dispositivos-online",
        })
        proxy = config.proxy_playwright()
        if proxy:
            # requests quer usuário/senha dentro da URL do proxy
            srv = proxy["server"]
            if proxy.get("username"):
                esquema, resto = srv.split("://", 1)
                srv = f"{esquema}://{proxy['username']}:{proxy.get('password', '')}@{resto}"
            self.http.proxies = {"http": srv, "https": srv}

    # ------------------------------------------------------------------ base
    def _json(self, metodo, caminho, **kwargs):
        url = config.URL_BASE + caminho
        try:
            r = self.http.request(metodo, url, allow_redirects=False, timeout=30, **kwargs)
        except requests.RequestException as erro:
            raise ErroAhgora(f"Falha de conexão com o Ahgora ({type(erro).__name__}).") from erro

        # Redirecionamento ou 401/403 = o site quer mandar a gente pro login
        if r.status_code in (301, 302, 303, 307, 308, 401, 403):
            raise SessaoExpirada("A sessão do Ahgora expirou. Clique em 'Entrar no Ahgora'.")
        if r.status_code != 200:
            raise RespostaInesperada(f"{caminho} respondeu HTTP {r.status_code}.")
        if "json" not in r.headers.get("content-type", ""):
            # Veio uma página HTML no lugar dos dados: quase sempre é a tela de login
            raise SessaoExpirada("O Ahgora devolveu uma página em vez de dados "
                                 "(a sessão provavelmente expirou). Clique em 'Entrar no Ahgora'.")
        try:
            dados = r.json()
        except ValueError as erro:
            raise RespostaInesperada(f"{caminho} devolveu um JSON inválido.") from erro
        if r.cookies:
            self._atualizar_cookies_salvos()
        return dados

    def _atualizar_cookies_salvos(self):
        """Se o servidor renovou algum cookie, guardamos a versão nova no state.json.

        Várias consultas rodam ao mesmo tempo: uma trava garante que só uma mexe no
        arquivo por vez, e a gravação é atômica (arquivo novo + troca), então ninguém
        lê um arquivo pela metade. Se der qualquer problema aqui, a consulta segue
        normal: guardar o cookie renovado é só uma conveniência."""
        with _TRAVA_SESSAO:
            try:
                estado = json.loads(config.ARQ_SESSAO.read_text(encoding="utf-8"))
                atuais = {(c.name, c.domain): c.value for c in self.http.cookies}
                mudou = False
                for c in estado.get("cookies", []):
                    chave = (c["name"], c.get("domain", ""))
                    if chave in atuais and c.get("value") != atuais[chave]:
                        c["value"] = atuais[chave]
                        mudou = True
                if mudou:
                    tmp = config.ARQ_SESSAO.with_suffix(".tmp")
                    tmp.write_text(json.dumps(estado), encoding="utf-8")
                    os.chmod(tmp, 0o600)
                    os.replace(tmp, config.ARQ_SESSAO)
            except (OSError, ValueError):
                pass

    # ------------------------------------------------------------- leituras
    def listar_funcionarios(self):
        dados = self._json("GET", "/funcionarios/getEmployeesEnrollment",
                           params={"devices_page": "true", "limit": "50", "offset": "0"})
        lista = dados.get("data") if isinstance(dados, dict) else None
        if dados.get("error") or not isinstance(lista, list):
            raise RespostaInesperada("A lista de funcionários veio num formato diferente do esperado.")

        funcionarios = []
        for item in lista:
            d = (item or {}).get("dados") or {}
            if d.get("nome") and d.get("matricula") not in (None, ""):
                funcionarios.append(Funcionario(nome=str(d["nome"]).strip(),
                                                matricula=str(d["matricula"]).strip()))

        total = dados.get("total")
        if not funcionarios or (isinstance(total, int) and len(funcionarios) < total):
            # Lista incompleta: melhor parar do que dizer "não encontrado" errado
            raise RespostaInesperada(
                f"A lista de funcionários veio incompleta ({len(funcionarios)} de {total}).")
        return funcionarios

    def buscar_em_funcionarios(self, texto):
        """Busca na lista da aba FUNCIONÁRIOS do site (inclui quem não está liberado
        para dispositivo, ex.: My Ahgora desligado). Só leitura."""
        dados = self._json("POST", "/funcionarios/tabela",
                           data={"filtro[busca]": texto, "filtro[busca_dep]": "", "offset": "0", "limit": "50", "paginacao": "true"},
                           headers={"Origin": config.URL_BASE, "X-Requested-With": "XMLHttpRequest",
                                    "Referer": f"{config.URL_BASE}/funcionarios"})
        itens = dados.get("dados") if isinstance(dados, dict) else None
        if not isinstance(itens, list):
            raise RespostaInesperada("A lista de Funcionários veio num formato diferente do esperado.")
        achados = []
        for item in itens:
            nome = _sem_html(str((item or {}).get("nome") or ""))
            mat = str((item or {}).get("matricula") or (item or {}).get("mat") or "").strip()
            if nome and mat:
                achados.append(Funcionario(nome=nome, matricula=mat))
        return achados

    def listar_dispositivos(self):
        dados = self._json("GET", "/batidaonline/makeTable")
        linhas = dados.get("aaData") if isinstance(dados, dict) else None
        if not isinstance(linhas, list):
            raise RespostaInesperada("A lista de dispositivos veio num formato diferente do esperado.")

        dispositivos = []
        for linha in linhas:
            if not isinstance(linha, list) or len(linha) < 9:
                raise RespostaInesperada("Uma linha da tabela de dispositivos mudou de formato.")
            rotulo = _sem_html(linha[0])
            nome, matricula = _quebrar_rotulo(rotulo)
            dispositivos.append(Dispositivo(
                rotulo=rotulo, nome=nome, matricula=matricula,
                status=_sem_html(linha[1]),
                data_cadastro=_sem_html(linha[2]),
                data_ativacao=_sem_html(linha[3]),
                chave=_sem_html(linha[5]),
                identity=_sem_html(linha[7]),
                tipo=_sem_html(linha[8]),
            ))
        return dispositivos

    # ------------------------------------------------------------- escritas
    # Valores copiados EXATAMENTE do que o formulário "Novo dispositivo" manda
    # (vistos no log da gravação). Só nome, CNPJ e matrícula mudam.
    MODELO_DISPOSITIVO = {
        "active": "0", "timezone": "America/Sao_Paulo", "device_type": "ahgora_multi_device",
        "startPeriod": "", "endPeriod": "", "activationKey": "",
        "enable_password_punch": "0", "is_repa": "0", "timezone_filter": "0",
        "break_device": "0", "enable_auto_update": "0", "default_computer": "0",
        "triple_validation": "off", "enable_punches_logs": "0", "enable_punch_backup": "0",
        "enable_punch_by_manager": "0", "save_photo_on_punch": "0",
        "enable_facial_recognition_flow": "0", "online_only": "0", "auto_timezone": "0",
        "only_with_location": "0", "only_inside_geofence": "0", "range_ip": "",
        "blink": "0", "smile": "0", "head_movement": "0",
        "hide_password_config_access": "0", "hide_reconfigure_multi": "0",
        "hide_punch_receipt_display_time": "0", "device_for_receipt_flag_multi": "0",
        "optionEmployeesFilter": "1", "useSelectAllEmployees": "0", "locations": [],
    }

    def _post_json(self, caminho, corpo):
        return self._json("POST", caminho, json=corpo,
                          headers={"Origin": config.URL_BASE, "Content-Type": "application/json"})

    def _permissoes(self):
        if not hasattr(self, "_cache_permissoes"):
            self._cache_permissoes = self._json("GET", "/api/empresas/getDevicesPermissions")
        return self._cache_permissoes

    def obter_locais(self):
        """Nomes das localizações (ex.: 'CEI PADRE AUGUSTINHO'), para sugerir nomes."""
        try:
            lista = self._permissoes()["data"]["locations"]
        except (KeyError, TypeError):
            return []
        return sorted({" ".join(str(x).split()) for x in lista if str(x).strip()})

    def obter_cnpj(self):
        dados = self._permissoes()
        try:
            cnpj = dados["data"]["cnpj"][0]["cnpj"]
        except (KeyError, IndexError, TypeError):
            raise RespostaInesperada("Não consegui ler o CNPJ da empresa no Ahgora.")
        if not cnpj:
            raise RespostaInesperada("O CNPJ da empresa veio vazio.")
        return cnpj

    def criar_dispositivo(self, nome, matriculas, cnpj):
        """Cria o dispositivo para uma ou várias matrículas. Devolve (chave_da_resposta, identity)."""
        if isinstance(matriculas, (str, int)):
            matriculas = [matriculas]
        corpo = dict(self.MODELO_DISPOSITIVO, name=nome, cnpj=cnpj,
                     employees=[str(m) for m in matriculas])
        resp = self._post_json("/batidaonline/setRegistration", corpo)
        if not isinstance(resp, dict) or resp.get("result") is not True:
            motivo = _motivo_do_ahgora(resp)
            log.error("criação recusada. campos da resposta: %s | motivo: %s",
                      sorted(resp.keys()) if isinstance(resp, dict) else type(resp).__name__, motivo)
            raise RespostaInesperada("O Ahgora recusou a criação do dispositivo."
                                     + (f" Motivo informado pelo Ahgora: \"{motivo}\"" if motivo else ""))
        chave, identity = str(resp.get("hash") or ""), str(resp.get("identity") or "")
        if not re.fullmatch(r"[0-9a-fA-F]{16,64}", identity):
            raise RespostaInesperada("O Ahgora respondeu à criação sem o identificador do "
                                     "dispositivo. Confira em 'Dispositivos online'.")
        return chave, identity

    def obter_dispositivo(self, identity):
        dados = self._json("GET", "/batidaonline/getRegistration", params={"identity": identity})
        if not isinstance(dados, dict):
            raise RespostaInesperada("Os detalhes do dispositivo vieram num formato inesperado.")
        return dados

    # Opções do formulário que viram "1"/"0" a partir dos detalhes do dispositivo
    FLAGS_EDICAO = [
        "enable_password_punch", "is_repa", "timezone_filter", "break_device", "enable_auto_update",
        "default_computer", "enable_punches_logs", "enable_punch_by_manager", "save_photo_on_punch",
        "enable_facial_recognition_flow", "online_only", "auto_timezone", "only_with_location",
        "only_inside_geofence", "blink", "smile", "head_movement", "hide_password_config_access",
        "hide_reconfigure_multi", "hide_punch_receipt_display_time", "device_for_receipt_flag_multi",
    ]

    def editar_dispositivo(self, reg, mudancas):
        """Salva um dispositivo existente mantendo TUDO como está, menos `mudancas`.

        `reg` são os detalhes lidos com obter_dispositivo(). Igual ao que o
        formulário de edição manda: o mesmo setRegistration + identity.
        """
        for k, v in reg.items():
            if any(p in k.lower() for p in ("period", "validity", "validade", "expir")) and v not in (None, "", False):
                raise RespostaInesperada("Esse dispositivo tem prazo de validade configurado. "
                                         "Faça esse ajuste direto no Ahgora.")
        if reg.get("locations"):
            raise RespostaInesperada("Esse dispositivo é liberado 'por local'. Faça esse ajuste direto no Ahgora.")
        if not reg.get("identity") or not reg.get("name"):
            raise RespostaInesperada("Os detalhes do dispositivo vieram incompletos.")

        um = lambda k: "1" if reg.get(k) else "0"
        corpo = dict(self.MODELO_DISPOSITIVO)
        corpo.update({k: um(k) for k in self.FLAGS_EDICAO})
        corpo.update(
            active=um("active"), name=reg["name"],
            timezone=reg.get("timezone") or "America/Sao_Paulo",
            device_type=reg.get("device_type") or "ahgora_multi_device",
            activationKey=str(reg.get("activationKey") or ""),
            triple_validation="on" if reg.get("triple_validation") else "off",
            range_ip=str(reg.get("range_ip") or ""),
            cnpj=reg.get("cnpj") or self.obter_cnpj(),
            employees=[str(x) for x in (reg.get("employees") or [])],
            identity=reg["identity"],
        )
        corpo.update(mudancas)
        resp = self._post_json("/batidaonline/setRegistration", corpo)
        if not isinstance(resp, dict) or resp.get("result") is not True:
            motivo = _motivo_do_ahgora(resp)
            log.error("edição recusada. campos da resposta: %s | motivo: %s",
                      sorted(resp.keys()) if isinstance(resp, dict) else type(resp).__name__, motivo)
            raise RespostaInesperada("O Ahgora recusou a alteração." + (f" Motivo: {motivo}." if motivo else ""))

    def arquivar_dispositivo(self, identity):
        resp = self._post_json("/batidaonline/removeRegistration", {"identity": identity})
        if not isinstance(resp, dict) or resp.get("result") is not True:
            raise RespostaInesperada("O Ahgora não confirmou o arquivamento.")
