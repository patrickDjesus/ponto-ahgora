"""Gravador de requisições com MÁSCARA (LGPD).

Queremos saber COMO o site conversa com o servidor, sem gravar dado pessoal:
  - só gravamos chamadas do próprio Ahgora (telemetria de terceiros é ignorada)
  - no app.ahgora.com.br, valores TÉCNICOS (true, "MRP", "America/Sao_Paulo"...)
    aparecem; campos pessoais (nome, matrícula, busca...) são DISFARÇADOS
  - no auth.ahgora.com.br (login), nenhum valor aparece (lá vai senha/captcha)
  - "disfarçar" = trocar letra por x/X e dígito por 9: "Ana 1234" -> "Xxx 9999".
    Assim dá pra ver o FORMATO sem ver o conteúdo.
  - headers: só os nomes, nunca os valores (lá ficam cookies/tokens)
"""
import json
import re
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

TIPOS_INTERESSANTES = {"xhr", "fetch"}

HOST_APP = "app.ahgora.com.br"
HOSTS_AHGORA = (".ahgora.com.br",)
HOSTS_IGNORADOS = ("ah-segment.ahgora.com.br",)  # telemetria

# Campos cujo VALOR pode identificar uma pessoa (comparação em minúsculas)
CAMPOS_PESSOAIS = {
    "nome", "name", "byname", "busca", "filtro[busca]", "filtro[busca_dep]",
    "employees", "matricula", "mat", "byenrollment", "email", "cpf", "pis",
    "password", "senha", "captcha", "token", "accesscode", "unique_user",
    "user_id", "username", "login",
}


def disfarcar(texto):
    """Troca letras por x/X e dígitos por 9, mantendo pontuação e tamanho."""
    texto = re.sub(r"[^\W\d_]", lambda m: "X" if m.group().isupper() else "x", str(texto))
    return re.sub(r"\d", "9", texto)


def disfarcar_html(texto):
    """Disfarça o texto visível e os valores de atributos, mas mantém as tags.

    '<a href="/x/123">ANA (55)</a>' -> '<a href="/x/999">XXX (99)</a>'
    """
    def tag(t):
        return re.sub(r'(["\'])(.*?)\1', lambda q: q.group(1) + disfarcar(q.group(2)) + q.group(1), t)
    partes = re.split(r"(<[^>]*>)", str(texto))
    return "".join(tag(p) if p.startswith("<") else disfarcar(p) for p in partes)


def _pessoal(chave):
    return str(chave).lower() in CAMPOS_PESSOAIS


def _host(url):
    return urlsplit(url).hostname or ""


def eh_do_ahgora(url):
    h = _host(url)
    return h.endswith(HOSTS_AHGORA) and h not in HOSTS_IGNORADOS


def mascarar_url(url, mostrar_valores=False):
    p = urlsplit(url)
    caminho = re.sub(r"\d{4,}", lambda m: disfarcar(m.group()), p.path)
    pares = []
    for k, v in parse_qsl(p.query, keep_blank_values=True):
        if mostrar_valores and not _pessoal(k):
            pares.append((k, v))
        else:
            pares.append((k, disfarcar(v)))
    return urlunsplit((p.scheme, p.netloc, caminho, urlencode(pares, safe="[]*"), ""))


def _chave_suspeita(k):
    # chave de dicionário que parece DADO (ex.: {"124539": {...}} ou um nome)
    k = str(k)
    return bool(re.search(r"\d{3,}", k)) or " " in k or len(k) > 40


def estrutura(valor, nivel=0, mostrar_valores=False, amostras=1):
    """Mostra o 'formato' do JSON.

    mostrar_valores=False -> só o tipo ("texto", "num", "bool")
    mostrar_valores=True  -> valor real nos campos técnicos e disfarçado nos pessoais
    amostras -> quantos itens de cada lista mostrar
    """
    if nivel > 8:
        return "..."
    rec = lambda v, n=nivel + 1: estrutura(v, n, mostrar_valores, amostras)
    if isinstance(valor, dict):
        saida = {}
        for k, v in valor.items():
            chave = "{chave-dado}" if _chave_suspeita(k) else k
            if chave in saida:
                continue
            if mostrar_valores and _pessoal(k):
                saida[chave] = _so_disfarce(v)
            else:
                saida[chave] = rec(v)
        return saida
    if isinstance(valor, list):
        if not valor:
            return []
        # lista curta (ex.: as 10 colunas de uma linha) aparece inteira
        n = len(valor) if len(valor) <= 12 else amostras
        return {"__lista_de__": len(valor), "itens": [rec(x) for x in valor[:n]]}
    if isinstance(valor, bool):
        return valor if mostrar_valores else "bool"
    if isinstance(valor, (int, float)):
        return valor if mostrar_valores else "num"
    if valor is None:
        return None
    if not mostrar_valores:
        return "texto"
    # texto em resposta pode ter HTML com nome dentro: disfarça sempre
    return disfarcar_html(valor) if "<" in valor else disfarcar(valor)


def _so_disfarce(v):
    if isinstance(v, list):
        return [_so_disfarce(x) for x in v[:3]]
    if isinstance(v, dict):
        return {k: _so_disfarce(x) for k, x in v.items()}
    return disfarcar(v) if isinstance(v, str) else v


def estrutura_corpo_req(texto, mostrar_valores=False):
    """Corpo de requisição: JSON, formulário ou outra coisa.

    Aqui (o que o NAVEGADOR manda), campos técnicos aparecem com valor REAL
    quando mostrar_valores=True, porque é isso que vamos imitar.
    """
    if not texto:
        return None
    try:
        dados = json.loads(texto)
        if mostrar_valores and isinstance(dados, dict):
            return {"json": {k: (_so_disfarce(v) if _pessoal(k) else v) for k, v in dados.items()}}
        return {"json": estrutura(dados)}
    except (ValueError, TypeError):
        pass
    campos = parse_qsl(texto, keep_blank_values=True)
    # Só é formulário de verdade se TODOS os nomes de campo forem "normais".
    # Corpo binário (telemetria compactada) gera nomes-lixo: tratamos como "outro".
    if campos and all(re.fullmatch(r"[\w.\[\]-]{1,60}", k, re.ASCII) for k, _ in campos):
        if mostrar_valores:
            return {"form": {k: (disfarcar(v) if _pessoal(k) else v) for k, v in campos}}
        return {"form": sorted({k for k, _ in campos})}
    return {"outro": f"{len(texto)} bytes"}


def resumir_resposta(resposta):
    req = resposta.request
    valores = _host(req.url) == HOST_APP  # só no app; no login, nada de valores
    registro = {
        "metodo": req.method,
        "url": mascarar_url(req.url, mostrar_valores=valores),
        "status": resposta.status,
        "tipo": req.resource_type,
        "headers_req": sorted(req.headers.keys()),
        "content_type": resposta.headers.get("content-type", ""),
        "corpo_req": estrutura_corpo_req(req.post_data, mostrar_valores=valores),
    }
    if "json" in registro["content_type"]:
        try:
            registro["corpo_resp"] = estrutura(resposta.json(), mostrar_valores=valores, amostras=3)
        except Exception as erro:  # redirect, corpo vazio etc.
            registro["corpo_resp"] = f"(não lido: {type(erro).__name__})"
    return registro
