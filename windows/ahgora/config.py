"""Configurações: lê o .env e define os caminhos do projeto.

Nada de senha/cookie aqui: tudo sensível vem do .env (fora do git).
"""
import os
import sys
from pathlib import Path
from urllib.parse import urlsplit

from dotenv import load_dotenv

if getattr(sys, "frozen", False):
    # Rodando como PontoAhgora.exe:
    #  - RAIZ (dados: sessão, mensagens, logs) = pasta onde está o .exe
    #  - RECURSOS (página e textos padrão) = arquivos empacotados dentro do .exe
    RAIZ = Path(sys.executable).resolve().parent
    RECURSOS = Path(getattr(sys, "_MEIPASS", RAIZ))
else:
    RAIZ = Path(__file__).resolve().parent.parent
    RECURSOS = RAIZ
load_dotenv(RAIZ / ".env")

URL_BASE = os.getenv("AHGORA_URL", "https://app.ahgora.com.br").rstrip("/")

ARQ_SESSAO = RAIZ / "sessao" / "state.json"
ARQ_USER_AGENT = RAIZ / "sessao" / "user_agent.txt"
PASTA_LOGS = RAIZ / "logs"
PASTA_PRINTS = RAIZ / "prints"
ARQ_MENSAGENS = RECURSOS / "config.toml"

# MODO TESTE (desligado por padrão, já validado): com MODO_TESTE=1 no .env,
# o dispositivo é criado com o nome "Teste" e aparece um botão para arquivá-lo.
MODO_TESTE = os.getenv("MODO_TESTE", "0").strip() == "1"

# Senha padrão do My Ahgora (a ferramenta só COMPARA com a da ficha para saber se a pessoa já trocou)
SENHA_PADRAO = os.getenv("SENHA_PADRAO", "1234567").strip()
NOME_DISPOSITIVO_TESTE = "Teste"

PORTA = int(os.getenv("PORTA", "8000"))


def proxy_playwright():
    """Monta o dicionário de proxy no formato que o Playwright espera.

    Aceita PROXY_SERVER do .env ou, se vazio, o HTTPS_PROXY do sistema.
    Se o usuário/senha vierem dentro da URL (http://user:pass@host:porta),
    separa, porque o Playwright quer esses dados em campos próprios.
    """
    bruto = (os.getenv("PROXY_SERVER") or os.getenv("HTTPS_PROXY")
             or os.getenv("https_proxy") or "").strip()
    if not bruto:
        return None
    partes = urlsplit(bruto if "://" in bruto else "http://" + bruto)
    proxy = {"server": f"{partes.scheme}://{partes.hostname}:{partes.port or 80}"}
    usuario = os.getenv("PROXY_USER") or partes.username
    senha = os.getenv("PROXY_PASS") or partes.password
    if usuario:
        proxy["username"] = usuario
        proxy["password"] = senha or ""
    bypass = os.getenv("PROXY_BYPASS", "localhost,127.0.0.1")
    if bypass:
        proxy["bypass"] = bypass
    return proxy
