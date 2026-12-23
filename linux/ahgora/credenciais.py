"""Dados de login do Ahgora (usado só para PREENCHER a tela de login).

- usuário e código da empresa: personalizado/login.json (não são segredo)
- senha: no CHAVEIRO do sistema (GNOME Keyring no Zorin), nunca em arquivo,
  nunca em log, e nunca devolvida para a página.
"""
import json
import os

from . import config

SERVICO = "ponto-ahgora"
CHAVE_SENHA = "senha-ahgora"
ARQ = config.RAIZ / "personalizado" / "login.json"


class ErroCredencial(Exception):
    pass


def _chaveiro():
    try:
        import keyring
        from keyring.errors import KeyringError
    except ImportError as erro:
        raise ErroCredencial("Falta a biblioteca do chaveiro. Rode: .venv/bin/pip install -r requirements.txt") from erro
    return keyring, KeyringError


def ler_publico():
    try:
        with open(ARQ, encoding="utf-8") as f:
            dados = json.load(f)
    except (OSError, ValueError):
        dados = {}
    return {"usuario": str(dados.get("usuario", "")), "empresa": str(dados.get("empresa", ""))}


def tem_senha():
    try:
        keyring, _ = _chaveiro()
        return bool(keyring.get_password(SERVICO, CHAVE_SENHA))
    except Exception:
        return False


def salvar(usuario, empresa, senha=None):
    usuario, empresa = str(usuario).strip(), str(empresa).strip()
    if not usuario:
        raise ErroCredencial("Preencha o usuário.")
    if senha:
        keyring, KeyringError = _chaveiro()
        try:
            keyring.set_password(SERVICO, CHAVE_SENHA, senha)
        except KeyringError as erro:
            raise ErroCredencial("O chaveiro do sistema não está disponível, então a senha NÃO foi salva. "
                                 "(Ele precisa da sessão do Zorin desbloqueada.)") from erro
    ARQ.parent.mkdir(exist_ok=True)
    tmp = ARQ.with_suffix(".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump({"usuario": usuario, "empresa": empresa}, f, ensure_ascii=False)
    os.replace(tmp, ARQ)


def apagar():
    try:
        ARQ.unlink()
    except FileNotFoundError:
        pass
    try:
        keyring, _ = _chaveiro()
        keyring.delete_password(SERVICO, CHAVE_SENHA)
    except Exception:
        pass


def obter():
    """Tudo, com a senha. Só o entrar.py usa (para preencher o login)."""
    dados = ler_publico()
    try:
        keyring, _ = _chaveiro()
        dados["senha"] = keyring.get_password(SERVICO, CHAVE_SENHA) or ""
    except Exception:
        dados["senha"] = ""
    return dados
