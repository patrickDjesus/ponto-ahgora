"""Funcionário no Ahgora: face (ver / pedir novo cadastro) e link da ficha.

Senha e My Ahgora NÃO são alterados pela ferramenta: o Salvar da ficha do Ahgora
monta a ficha inteira por script, e reproduzir isso por fora arriscaria estragar
o cadastro. Por isso a ferramenta só abre a ficha certa no navegador.
"""
import base64
import logging
import re
from html.parser import HTMLParser
from urllib.parse import urlsplit

import requests

from . import config
from .cliente import ErroAhgora, RespostaInesperada

TAMANHO_MAX_IMAGEM = 5_000_000
log = logging.getLogger("ponto")


def _matricula_ok(matricula):
    m = str(matricula).strip()
    if not re.fullmatch(r"[0-9A-Za-z.\-/]{1,30}", m):
        raise ErroAhgora("Matrícula inválida.")
    return m


# ============================== FACE ==============================
def ver_face(cliente, matricula):
    m = _matricula_ok(matricula)
    resp = cliente._json("GET", "/funcionarios/showEmployeeFaceId/ajax", params={"matric": m},
                         headers={"Content-Type": "application/json"})
    if not isinstance(resp, dict):
        raise RespostaInesperada("Resposta estranha do Ahgora ao buscar a face.")
    dados = resp.get("data") if isinstance(resp.get("data"), dict) else {}
    if resp.get("error") or not dados:
        return {"tem_face": False, "novo_cadastro": False, "imagem": None, "quando": None,
                "motivo": "Sem face cadastrada no Ahgora."}
    imagem, motivo = _baixar_imagem(cliente, str(dados.get("filename") or ""))
    return {"tem_face": True, "novo_cadastro": bool(dados.get("new_register")),
            "quando": dados.get("timestamp"), "imagem": imagem, "motivo": motivo}


def _baixar_imagem(cliente, ref):
    """A face vem como endereço (ou já como imagem). Volta uma imagem pronta pra tela
    (data:...), sem gravar nada em disco."""
    ref = ref.strip()
    if not ref:
        return None, "O Ahgora não mandou a imagem."
    if ref.startswith("data:image/"):
        return ref, None
    if re.fullmatch(r"[A-Za-z0-9+/=\s]{200,}", ref):          # base64 puro
        return "data:image/jpeg;base64," + ref.replace("\n", ""), None
    url = ref if ref.startswith("http") else config.URL_BASE + ("" if ref.startswith("/") else "/") + ref
    try:
        r = cliente.http.get(url, timeout=30, stream=True,
                             headers={"Accept": "image/avif,image/webp,image/*,*/*;q=0.8",
                                      "Referer": f"{config.URL_BASE}/funcionarios"})
        conteudo = r.raw.read(TAMANHO_MAX_IMAGEM + 1, decode_content=True) if r.status_code == 200 else b""
        tipo = _tipo_da_imagem(conteudo)          # pelo conteúdo: servidores de arquivo mandam "octet-stream"
        if r.status_code != 200 or not tipo:
            log.warning("face: imagem não veio (HTTP %s, tipo '%s', servidor %s)", r.status_code,
                        r.headers.get("content-type", "")[:40], urlsplit(url).hostname)
            return None, "Não consegui carregar a foto (o Ahgora não liberou a imagem)."
        if len(conteudo) > TAMANHO_MAX_IMAGEM:
            return None, "A foto é grande demais para mostrar."
        return f"data:{tipo};base64,{base64.b64encode(conteudo).decode()}", None
    except requests.RequestException as erro:
        log.warning("face: falha ao baixar a imagem (%s, servidor %s)", type(erro).__name__, urlsplit(url).hostname)
        return None, "Não consegui carregar a foto (falha de conexão)."


def _tipo_da_imagem(b):
    if b[:3] == b"\xff\xd8\xff":
        return "image/jpeg"
    if b[:8] == b"\x89PNG\r\n\x1a\n":
        return "image/png"
    if b[:4] == b"RIFF" and b[8:12] == b"WEBP":
        return "image/webp"
    if b[:6] in (b"GIF87a", b"GIF89a"):
        return "image/gif"
    return None


def resetar_face(cliente, matricula):
    m = _matricula_ok(matricula)
    resp = cliente._post_json("/funcionarios/enableFaceIdRegister/ajax", {"account": m, "newRegister": True})
    if resp is True or (isinstance(resp, dict) and (resp.get("result") is True or resp.get("error") is False)):
        return True
    raise RespostaInesperada("O Ahgora não confirmou o reset da face.")


# ============================== SENHA ==============================
CAMPO_SENHA = "dados[dados][cod_cracha]"          # senha do My Ahgora (texto puro enquanto for a padrão)
CAMPO_SENHA_MD5 = "dados[dados][cod_cracha_md5]"  # aparece quando a pessoa trocou (fica guardada embaralhada)
CAMPO_EMAIL = "dados[dados][email]"


class _CamposSenha(HTMLParser):
    def __init__(self):
        super().__init__()
        self.valores = {}

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "input" and a.get("name") in (CAMPO_SENHA, CAMPO_SENHA_MD5, CAMPO_EMAIL) and a.get("name") not in self.valores:
            self.valores[a["name"]] = (a.get("value") or "").strip()


def dados_basicos(cliente, matricula):
    """Lê a ficha (só leitura) e devolve {"senha": 'padrao'|'alterada'|None, "email": str|None}.
    A senha é comparada e jogada fora na hora: nunca é guardada nem registrada.
    O e-mail vai só para a tela (memória); nunca para log ou arquivo."""
    m = _matricula_ok(matricula)
    r = cliente.http.get(_url_da_ficha(cliente, m), timeout=20)
    if r.status_code != 200:
        return {"senha": None, "email": None}
    p = _CamposSenha()
    p.feed(r.text)
    senha, embaralhada = p.valores.get(CAMPO_SENHA), p.valores.get(CAMPO_SENHA_MD5)
    if senha is None:
        return {"senha": None, "email": None}            # não é a ficha (ex.: caiu no login)
    status = "padrao" if senha == config.SENHA_PADRAO else "alterada" if (senha or embaralhada) else None
    return {"senha": status, "email": p.valores.get(CAMPO_EMAIL, "")}


def senha_status(cliente, matricula):
    """'padrao' (ainda é a senha padrão), 'alterada' (a pessoa já trocou) ou None (não deu pra saber)."""
    return dados_basicos(cliente, matricula)["senha"]


# ============================== FICHA ==============================
def _url_da_ficha(cliente, m):
    """Pega o link REAL do botão "Editar" na lista de funcionários do Ahgora (sem chutar endereço)."""
    try:
        r = cliente._json("POST", "/funcionarios/tabela",
                          data={"filtro[busca]": m, "filtro[busca_dep]": "", "offset": "0", "limit": "50", "paginacao": "true"},
                          headers={"Origin": config.URL_BASE, "X-Requested-With": "XMLHttpRequest",
                                   "Referer": f"{config.URL_BASE}/funcionarios"})
        itens = r.get("dados") if isinstance(r, dict) else None
        for item in itens or []:
            if str(item.get("matricula") or item.get("mat") or "").strip() != m:
                continue
            links = [o.get("href") for o in (item.get("options") or []) if isinstance(o, dict) and o.get("href")]
            if links:
                href = links[0]                                  # 1º botão da linha = "Editar funcionário"
                caminho = urlsplit(href).path
                log.debug("ficha: link de edição achado na lista: %s", caminho)
                return requests.compat.urljoin(config.URL_BASE + "/", href)
    except ErroAhgora:
        raise
    except Exception:  # lista em formato estranho: cai no endereço padrão
        pass
    log.info("ficha: link de edição NÃO achado na lista; usando o padrão")
    return f"{config.URL_BASE}/funcionarios/edita/?matric={m}"
