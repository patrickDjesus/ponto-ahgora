"""A ferramenta: uma página local em http://127.0.0.1:8000

Uso:  python app.py   (ou ./iniciar.sh)

Só escuta em 127.0.0.1, ou seja, só o seu PC acessa (ninguém da rede).
"""
import logging
import json
import os
import re
import subprocess
import time
import sys
import threading
import traceback
import webbrowser
from logging.handlers import RotatingFileHandler

import uvicorn
from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from ahgora import atualizar, config, credenciais, janela, mensagens, servico
from ahgora.versao import VERSAO
from ahgora.cliente import ErroAhgora, SessaoExpirada

# ---- log em arquivo (sem nomes nem matrículas; só eventos e erros) ----
config.PASTA_LOGS.mkdir(mode=0o700, exist_ok=True)
_handler = RotatingFileHandler(config.PASTA_LOGS / "ferramenta.log",
                               maxBytes=1_000_000, backupCount=3, encoding="utf-8")
_handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
log = logging.getLogger("ponto")
log.setLevel(logging.INFO)
log.addHandler(_handler)

app = FastAPI(docs_url=None, redoc_url=None)
# fontes guardadas junto com a ferramenta (não depende do Google nem da internet)
app.mount("/fontes", StaticFiles(directory=config.RECURSOS / "static" / "fonts"), name="fontes")
# estilo.css e app.js da página
app.mount("/static", StaticFiles(directory=config.RECURSOS / "static"), name="static")

# ---- desliga sozinha depois de um tempo sem uso (roda escondida, sem terminal) ----
HORAS_SEM_USO = float(os.getenv("HORAS_SEM_USO", "4"))
_ultimo_uso = time.time()


@app.middleware("http")
async def marcar_uso(request, call_next):
    global _ultimo_uso
    _ultimo_uso = time.time()
    resposta = await call_next(request)
    # página, estilo e script: sempre a versão nova (sem isso o navegador
    # reaproveitava os arquivos antigos e a tela não mudava depois de atualizar)
    if request.url.path == "/" or request.url.path.startswith("/static/"):
        resposta.headers["Cache-Control"] = "no-store"
    return resposta


def _vigiar_inatividade():
    while True:
        time.sleep(60)
        if time.time() - _ultimo_uso > HORAS_SEM_USO * 3600:
            log.info("desligando por inatividade")
            os._exit(0)


class Busca(BaseModel):
    nome: str
    atualizar: bool = False


class Criacao(BaseModel):
    matricula: str
    confirmado: bool = False
    substituir: bool = False


class Coletivo(BaseModel):
    nome: str
    matriculas: list[str]
    confirmado: bool = False


class ListaNomes(BaseModel):
    nomes: list[str]


class Arquivo(BaseModel):
    identity: str


class Iphone(BaseModel):
    identity: str
    matricula: str
    confirmado: bool = False


class Mensagem(BaseModel):
    chave: str
    texto: str


class Login(BaseModel):
    usuario: str
    empresa: str = ""
    senha: str | None = None  # vazio = manter a senha que já está salva


def _executar(funcao, *args):
    """Roda a função e transforma qualquer erro numa resposta clara pra página."""
    try:
        return {"ok": True, **funcao(*args)}
    except SessaoExpirada as erro:
        return JSONResponse({"ok": False, "tipo": "sessao", "erro": str(erro)}, status_code=401)
    except ErroAhgora as erro:
        log.warning("erro: %s", erro)
        return JSONResponse({"ok": False, "tipo": "ahgora", "erro": str(erro)}, status_code=502)
    except Exception:
        log.error("erro inesperado:\n%s", traceback.format_exc())
        return JSONResponse({"ok": False, "tipo": "interno",
                             "erro": "Erro inesperado na ferramenta. Nada foi enviado. "
                                     "Detalhes em logs/ferramenta.log."}, status_code=500)


@app.get("/")
def pagina():
    return FileResponse(config.RECURSOS / "static" / "index.html")


@app.get("/api/info")
def info():
    return {"modo_teste": config.MODO_TESTE, "nome_teste": config.NOME_DISPOSITIVO_TESTE, "versao": VERSAO}


class Confirmacao(BaseModel):
    confirmado: bool = False


@app.get("/api/atualizacao")
def api_atualizacao():
    """Só pergunta ao GitHub se tem versão nova."""
    try:
        return {"ok": True, **atualizar.checar()}
    except atualizar.ErroAtualizacao as erro:
        # não é falha da ferramenta (ex.: sem internet ou sem versão publicada): responde normal, com o aviso
        return {"ok": False, "tipo": "atualizacao", "erro": str(erro), "atual": VERSAO}


@app.post("/api/atualizacao/aplicar")
def api_atualizacao_aplicar(c: Confirmacao):
    if not c.confirmado:
        return JSONResponse({"ok": False, "tipo": "atualizacao", "erro": "Atualização sem confirmação."}, status_code=400)
    try:
        r = atualizar.aplicar()
    except atualizar.ErroAtualizacao as erro:
        return JSONResponse({"ok": False, "tipo": "atualizacao", "erro": str(erro)}, status_code=502)
    except Exception:
        log.exception("falha na atualização")
        return JSONResponse({"ok": False, "tipo": "atualizacao",
                             "erro": "A atualização falhou. Detalhes em logs/ferramenta.log."}, status_code=500)
    atualizar.reiniciar()      # fecha e liga a versão nova; a página espera e recarrega
    return {"ok": True, **r}


@app.post("/api/aquecer")
def api_aquecer():
    return _executar(servico.aquecer)


@app.post("/api/buscar")
def api_buscar(b: Busca):
    return _executar(servico.pesquisar, b.nome, b.atualizar)


@app.post("/api/criar")
def api_criar(c: Criacao):
    if not c.confirmado:
        return JSONResponse({"ok": False, "tipo": "ahgora", "erro": "Criação sem confirmação."},
                            status_code=400)
    return _executar(servico.criar, c.matricula, c.substituir)


@app.post("/api/coletivo")
def api_coletivo(c: Coletivo):
    if not c.confirmado:
        return JSONResponse({"ok": False, "tipo": "ahgora", "erro": "Criação sem confirmação."},
                            status_code=400)
    return _executar(servico.criar_coletivo, c.nome, c.matriculas)


class ColetivoLocais(BaseModel):
    atualizar: bool = False


class ColetivoIds(BaseModel):
    identities: list[str]


class ColetivoAbrir(BaseModel):
    identity: str


class ColetivoEdicao(BaseModel):
    identity: str
    matriculas: list[str]
    originais: list[str]
    confirmado: bool = False


@app.post("/api/coletivo/locais")
def api_coletivo_locais(c: ColetivoLocais):
    return _executar(servico.coletivo_locais, c.atualizar)


@app.post("/api/coletivo/contar")
def api_coletivo_contar(c: ColetivoIds):
    return _executar(servico.coletivo_contar, c.identities)


@app.post("/api/coletivo/abrir")
def api_coletivo_abrir(c: ColetivoAbrir):
    return _executar(servico.coletivo_abrir, c.identity)


@app.get("/api/sugestoes")
def api_sugestoes():
    return _executar(servico.nomes_para_sugestao)


@app.post("/api/coletivo/salvar")
def api_coletivo_salvar(c: ColetivoEdicao):
    if not c.confirmado:
        return JSONResponse({"ok": False, "tipo": "ahgora", "erro": "Alteração sem confirmação."},
                            status_code=400)
    return _executar(servico.coletivo_salvar, c.identity, c.matriculas, c.originais)


@app.post("/api/resolver-nomes")
def api_resolver(l: ListaNomes):
    return _executar(servico.resolver_nomes, l.nomes)


@app.get("/api/locais")
def api_locais():
    return _executar(servico.locais)


@app.get("/api/mensagens")
def api_mensagens():
    return {"ok": True, "modelos": mensagens.listar(), "exemplo": mensagens.EXEMPLO}


@app.post("/api/mensagens")
def api_salvar_mensagem(m: Mensagem):
    try:
        texto = mensagens.salvar(m.chave, m.texto)
    except mensagens.MensagemInvalida as erro:
        return JSONResponse({"ok": False, "tipo": "validacao", "erro": str(erro)}, status_code=400)
    log.info("mensagem '%s' atualizada", m.chave)
    return {"ok": True, "texto": texto}


@app.get("/api/login-config")
def api_login_config():
    # a senha NUNCA volta para a página: só se existe ou não
    return {"ok": True, **credenciais.ler_publico(), "tem_senha": credenciais.tem_senha()}


@app.post("/api/login-config")
def api_salvar_login(l: Login):
    try:
        credenciais.salvar(l.usuario, l.empresa, l.senha or None)
    except credenciais.ErroCredencial as erro:
        return JSONResponse({"ok": False, "tipo": "validacao", "erro": str(erro)}, status_code=400)
    log.info("dados de login atualizados (senha alterada: %s)", bool(l.senha))
    return {"ok": True, **credenciais.ler_publico(), "tem_senha": credenciais.tem_senha()}


@app.delete("/api/login-config")
def api_apagar_login():
    credenciais.apagar()
    log.info("dados de login apagados")
    return {"ok": True}


@app.post("/api/corrigir-iphone")
def api_corrigir_iphone(c: Iphone):
    if not c.confirmado:
        return JSONResponse({"ok": False, "tipo": "ahgora", "erro": "Alteração sem confirmação."}, status_code=400)
    return _executar(servico.corrigir_iphone, c.identity, c.matricula)


class Matricula(BaseModel):
    matricula: str
    confirmado: bool = False


class AcaoFicha(BaseModel):
    matricula: str
    acao: str
    confirmado: bool = False


@app.post("/api/face")
def api_face(m: Matricula):
    return _executar(servico.face_ver, m.matricula)


@app.post("/api/face/resetar")
def api_face_resetar(m: Matricula):
    if not m.confirmado:
        return JSONResponse({"ok": False, "tipo": "ahgora", "erro": "Reset sem confirmação."}, status_code=400)
    return _executar(servico.face_resetar, m.matricula)


@app.post("/api/abrir-ficha")
def api_abrir_ficha(m: Matricula):
    """Abre a ficha da pessoa no Ahgora no navegador padrão. A ferramenta não altera nada."""
    r = _executar(servico.url_da_ficha, m.matricula)
    if not isinstance(r, dict):
        return r          # erro (sessão expirada etc.) já formatado
    url = r["url"]
    from urllib.parse import urlsplit
    if urlsplit(url).hostname != urlsplit(config.URL_BASE).hostname:
        return JSONResponse({"ok": False, "tipo": "ahgora", "erro": "Link estranho na lista do Ahgora."}, status_code=502)
    # abre no navegador padrão do computador (ex.: Google Chrome), não no Chromium da ferramenta
    webbrowser.open(url, new=2)
    log.info("ficha aberta no Ahgora para edição manual")
    return {"ok": True}


_trava_ficha = threading.Lock()


def _na_ficha(m, extra, o_que):
    """Roda ahgora/reset_senha.py (troca UM campo da ficha pela página, com travas) e devolve o resultado."""
    matricula = m.strip()
    if not re.fullmatch(r"[0-9A-Za-z.\-/]{1,30}", matricula):
        return JSONResponse({"ok": False, "tipo": "ahgora", "erro": "Matrícula inválida."}, status_code=400)
    if not _trava_ficha.acquire(blocking=False):
        return JSONResponse({"ok": False, "tipo": "ahgora", "erro": "Já tem uma alteração de ficha em andamento."}, status_code=409)
    try:
        comando = ([sys.executable, "--resetar", matricula, *extra] if getattr(sys, "frozen", False)
                   else [sys.executable, "-m", "ahgora.reset_senha", matricula, *extra])
        r = subprocess.run(comando, cwd=config.RAIZ, timeout=8 * 60, capture_output=True, text=True,
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        linha = next((l for l in reversed(r.stdout.splitlines()) if l.startswith("RESULTADO: ")), "")
        resultado = json.loads(linha[len("RESULTADO: "):]) if linha else {"ok": False, "erro": "Não respondeu."}
    except subprocess.TimeoutExpired:
        resultado = {"ok": False, "erro": "Demorou demais. Confira a ficha no Ahgora."}
    except (ValueError, OSError):
        resultado = {"ok": False, "erro": "Falhou ao iniciar."}
    finally:
        _trava_ficha.release()
    servico._cache_senha.pop(matricula, None)
    servico.invalidar_cache()
    log.info("%s: %s", o_que, "ok" if resultado.get("ok") else "não feito")
    if not resultado.get("ok"):
        return JSONResponse({"ok": False, "tipo": "ahgora", "erro": resultado.get("erro")}, status_code=502)
    return resultado


@app.post("/api/senha/resetar")
def api_senha_resetar(m: Matricula):
    """Volta a senha do My Ahgora para a padrão (pela página da ficha, com travas e conferência)."""
    if not m.confirmado:
        return JSONResponse({"ok": False, "tipo": "ahgora", "erro": "Reset sem confirmação."}, status_code=400)
    return _na_ficha(m.matricula, [], "reset de senha")


@app.post("/api/app/ativar")
def api_app_ativar(m: Matricula):
    """Liga o My Ahgora (App Meu Registro de Ponto) na ficha, pela página, com travas e conferência."""
    if not m.confirmado:
        return JSONResponse({"ok": False, "tipo": "ahgora", "erro": "Ativação sem confirmação."}, status_code=400)
    return _na_ficha(m.matricula, ["--ativar-app"], "ativação do My Ahgora")


class NovoEmail(BaseModel):
    matricula: str
    email: str
    antigo: str | None = None      # preenchido = corrigir (só se o Ahgora ainda tiver esse)
    confirmado: bool = False


@app.post("/api/email/cadastrar")
def api_email_cadastrar(e: NovoEmail):
    """Cadastra o e-mail na ficha, SÓ se ela estiver sem e-mail."""
    if not e.confirmado:
        return JSONResponse({"ok": False, "tipo": "ahgora", "erro": "Cadastro sem confirmação."}, status_code=400)
    extra = ["--email", e.email.strip()[:120]]
    if e.antigo is not None:
        extra += ["--antigo", e.antigo.strip()[:120]]
    return _na_ficha(e.matricula, extra, "correção de e-mail" if e.antigo is not None else "cadastro de e-mail")


@app.post("/api/arquivar-teste")
def api_arquivar(a: Arquivo):
    return _executar(servico.arquivar_teste, a.identity)


@app.post("/api/login")
def api_login():
    """Abre o navegador visível para login (roda o entrar.py e espera terminar)."""
    try:
        comando = ([sys.executable, "--entrar"] if getattr(sys, "frozen", False)
                   else [sys.executable, str(config.RAIZ / "entrar.py")])
        r = subprocess.run(comando, cwd=config.RAIZ, timeout=11 * 60,
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except subprocess.TimeoutExpired:
        return JSONResponse({"ok": False, "erro": "O login demorou demais."}, status_code=504)
    if r.returncode != 0:
        return JSONResponse({"ok": False, "erro": "Login não concluído."}, status_code=400)
    servico.invalidar_cache()
    return {"ok": True}


def _abrir_janela_e_vigiar(url):
    """Abre a janela própria. Quando você fecha a janela, a ferramenta desliga."""
    time.sleep(1.2)  # dá tempo do servidor subir
    if os.getenv("SEM_JANELA"):  # usado nos testes automáticos
        return
    proc = janela.abrir(url)
    if proc is None:
        return  # abriu no navegador padrão: quem desliga é o vigia de inatividade
    inicio = time.time()
    codigo = proc.wait()
    if time.time() - inicio < 5:
        # Fechou rápido demais: o navegador recusou o modo janela. Plano B: aba normal.
        if codigo != 0:
            log.warning("janela própria não abriu (código %s); usando o navegador padrão", codigo)
            webbrowser.open(url)
        return
    log.info("janela fechada: desligando")
    os._exit(0)


def iniciar():
    url = f"http://127.0.0.1:{config.PORTA}"
    print(f"Ferramenta rodando em {url}")
    threading.Thread(target=_abrir_janela_e_vigiar, args=(url,), daemon=True).start()
    threading.Thread(target=_vigiar_inatividade, daemon=True).start()
    uvicorn.run(app, host="127.0.0.1", port=config.PORTA, log_level="warning", log_config=None)


if __name__ == "__main__":
    iniciar()
