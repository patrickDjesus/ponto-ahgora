"""Tudo que tem a ver com abrir o navegador e guardar/validar a sessão."""
import os
from datetime import datetime

from playwright.sync_api import TimeoutError as PWTimeout

from . import config

# Resultados possíveis da checagem de sessão
OK = "ok"
EXPIRADA = "expirada"
DESCONHECIDA = "desconhecida"  # tela inesperada: melhor parar do que adivinhar


def abrir_navegador(playwright, visivel=False):
    opcoes = {"headless": not visivel}
    proxy = config.proxy_playwright()
    if proxy:
        opcoes["proxy"] = proxy
    if os.getenv("CHROMIUM_PATH"):  # opcional: usar um navegador específico
        opcoes["executable_path"] = os.getenv("CHROMIUM_PATH")
        return playwright.chromium.launch(**opcoes)
    # No Windows usamos o Edge (vem instalado); se não tiver, o Chrome.
    for canal in ("msedge", "chrome"):
        try:
            return playwright.chromium.launch(channel=canal, **opcoes)
        except Exception:
            continue
    raise RuntimeError("Não encontrei o Microsoft Edge nem o Google Chrome neste computador.")


def novo_contexto(navegador):
    """Um 'contexto' é tipo uma janela anônima isolada.

    Se já existe sessão salva, carregamos os cookies dela, e o site
    acha que você continua logado.
    """
    opcoes = {
        "locale": "pt-BR",
        "timezone_id": "America/Sao_Paulo",
        "viewport": {"width": 1400, "height": 900},
    }
    if config.ARQ_SESSAO.exists():
        opcoes["storage_state"] = str(config.ARQ_SESSAO)
    return navegador.new_context(**opcoes)


def salvar_sessao(contexto):
    config.ARQ_SESSAO.parent.mkdir(mode=0o700, exist_ok=True)
    contexto.storage_state(path=str(config.ARQ_SESSAO))
    os.chmod(config.ARQ_SESSAO, 0o600)  # só o seu usuário do Linux lê
    # Guardamos também a "identidade" do navegador (User-Agent): assim as
    # chamadas feitas pelo Python se parecem com as do navegador que logou.
    if contexto.pages:
        ua = contexto.pages[0].evaluate("navigator.userAgent")
        config.ARQ_USER_AGENT.write_text(ua, encoding="utf-8")


def checar_sessao(pagina, timeout_ms=20000):
    """Abre a tela de Funcionários e vê o que aparece.

    - botão "Novo Funcionário" visível -> logado (OK)
    - campo de senha visível           -> caiu no login (EXPIRADA)
    - nenhum dos dois                  -> tela estranha (DESCONHECIDA)
    """
    pagina.goto(f"{config.URL_BASE}/funcionarios", wait_until="domcontentloaded")
    logado = pagina.get_by_text("Novo Funcionário", exact=True)
    tela_login = pagina.locator("input[type=password]")
    try:
        logado.or_(tela_login).first.wait_for(state="visible", timeout=timeout_ms)
    except PWTimeout:
        return DESCONHECIDA
    return OK if logado.first.is_visible() else EXPIRADA


def salvar_print(pagina, motivo):
    """Print da tela pra ajudar a depurar. Fica em prints/ (fora do git)."""
    config.PASTA_PRINTS.mkdir(mode=0o700, exist_ok=True)
    nome = f"{datetime.now():%Y%m%d_%H%M%S}_{motivo}.png"
    caminho = config.PASTA_PRINTS / nome
    pagina.screenshot(path=str(caminho), full_page=True)
    return caminho
