"""Descobre, SÓ LENDO, se dá para saber pelo Ahgora se a senha do My Ahgora ainda é a padrão.

Uso:  .venv/bin/python checar_senha.py MATRICULA_COM_SENHA_PADRAO MATRICULA_COM_SENHA_TROCADA

Não altera nada (só GET) e NÃO mostra nenhum valor: só os NOMES dos campos e se o valor
de cada um bate com a senha padrão (em texto ou embaralhada em MD5/SHA). Pode me mandar
a saída inteira.
"""
import hashlib
import re
import sys
from html.parser import HTMLParser

from ahgora import config, ficha
from ahgora.cliente import ClienteAhgora

PADRAO = "1234567"
SUSPEITOS = re.compile(r"senha|pass|pwd|pin|cracha|mobile|app|acesso|login", re.I)
HASHES = {"texto puro": PADRAO, **{nome: getattr(hashlib, nome)(PADRAO.encode()).hexdigest()
                                   for nome in ("md5", "sha1", "sha256")}}


class Campos(HTMLParser):
    def __init__(self):
        super().__init__()
        self.campos = []          # (tag, nome, tipo, valor)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("input", "select", "textarea") and a.get("name"):
            self.campos.append((tag, a["name"], a.get("type", ""), a.get("value") or ""))


def descrever(valor):
    v = str(valor or "")
    if not v:
        return "vazio"
    bate = [nome for nome, h in HASHES.items() if v.lower() == h.lower()]
    if bate:
        return f"BATE COM A SENHA PADRÃO ({', '.join(bate)})"
    forma = ("parece hash" if re.fullmatch(r"[0-9a-fA-F]{32}|[0-9a-fA-F]{40}|[0-9a-fA-F]{64}|\$2[aby]\$.{56}", v)
             else "só números" if v.isdigit() else "texto")
    return f"preenchido, {len(v)} caracteres, {forma}, NÃO bate com a padrão"


def checar(cli, matricula):
    print(f"\n===== matrícula informada nº {sys.argv.index(matricula)} =====")
    # 1) lista de funcionários (a mesma que a ferramenta já lê)
    dados = cli._json("GET", "/funcionarios/getEmployeesEnrollment",
                      params={"devices_page": "true", "limit": "50", "offset": "0"})
    item = next((i for i in dados.get("data") or [] if str(((i or {}).get("dados") or {}).get("matricula", "")).strip() == matricula), None)
    if item is None:
        print("lista de funcionários: matrícula não está na lista")
    else:
        def chaves(d, prefixo=""):
            for k, v in (d or {}).items():
                if isinstance(v, dict):
                    yield from chaves(v, prefixo + k + ".")
                else:
                    yield prefixo + k, v
        todas = list(chaves(item))
        print(f"lista de funcionários: {len(todas)} campos. Nomes: {', '.join(k for k, _ in todas)}")
        for k, v in todas:
            if SUSPEITOS.search(k):
                print(f"   * {k}: {descrever(v)}")
    # 2) ficha do funcionário (página de edição; só leitura)
    url = ficha._url_da_ficha(cli, matricula)
    r = cli.http.get(url, timeout=30)
    print(f"ficha: HTTP {r.status_code}, {len(r.text)} caracteres")
    p = Campos()
    p.feed(r.text)
    print(f"ficha: {len(p.campos)} campos de formulário no HTML")
    for tag, nome, tipo, valor in p.campos:
        if SUSPEITOS.search(nome):
            print(f"   * {nome} ({tag} {tipo}): {descrever(valor)}")
    nomes_js = sorted(set(re.findall(r"[\"']([A-Za-z_]*(?:senha|password|passwd|pin)[A-Za-z_]*)[\"']", r.text, re.I)))
    if nomes_js:
        print(f"ficha: nomes ligados a senha nos scripts: {', '.join(nomes_js)}")


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    if not config.ARQ_SESSAO.exists():
        print("Sem sessão salva. Abra a ferramenta e entre no Ahgora primeiro.")
        sys.exit(1)
    cli = ClienteAhgora()
    for m in sys.argv[1:]:
        try:
            checar(cli, m.strip())
        except Exception as erro:          # mostra só o tipo do erro, nada de dados
            print(f"erro: {type(erro).__name__}: {str(erro)[:120]}")
    print("\nPronto. Pode me mandar tudo que apareceu acima (não tem nenhum valor de senha).")


if __name__ == "__main__":
    main()
