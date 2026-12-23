"""TESTE SEM SALVAR: dá para resetar a senha clicando na ficha do Ahgora por um navegador escondido?

Uso:  .venv/bin/python checar_reset.py MATRICULA

O que faz (nada é gravado no Ahgora):
1. Abre a ficha da pessoa numa janela do navegador, já logada com a sessão da ferramenta
   (se o Ahgora pedir login nessa janela, é só entrar por ela: o teste espera).
2. Escreve 1234567 no campo da senha e clica em Salvar.
3. BLOQUEIA o envio no último instante (qualquer pedido que altere algo é barrado) e
   olha o que o site ia mandar: se a senha ia junto e se mais algum campo ia mudar.

A saída mostra só NOMES de campos, nunca valores (sem CPF, sem senha). Pode mandar inteira.
"""
import json
import re
import sys
import time
from urllib.parse import parse_qsl, urlsplit

from playwright.sync_api import sync_playwright

from ahgora import config, ficha
from ahgora.cliente import ClienteAhgora
from ahgora.sessao import abrir_navegador

CAMPO = ficha.CAMPO_SENHA
SENHA = config.SENHA_PADRAO

PEGAR_CAMPOS = """() => {
  const v = {};
  for (const e of document.querySelectorAll('input[name], select[name], textarea[name]')) {
    if ((e.type === 'checkbox' || e.type === 'radio') && !e.checked) continue;
    if (e.type === 'file') continue;
    const n = e.name; v[n] = n in v ? [].concat(v[n], e.value) : e.value;
  }
  return v;
}"""


def _campos_do_pedido(req):
    corpo = req.post_data or ""
    tipo = (req.headers.get("content-type") or "").split(";")[0]
    if "json" in tipo:
        try:
            dados = json.loads(corpo)
        except ValueError:
            return tipo, {}
        plano = {}
        def andar(x, pre=""):
            if isinstance(x, dict):
                for k, val in x.items():
                    andar(val, f"{pre}[{k}]" if pre else str(k))
            else:
                plano[pre] = x
        andar(dados)
        return tipo, plano
    plano = {}
    for k, val in parse_qsl(corpo, keep_blank_values=True):
        plano[k] = plano[k] + [val] if isinstance(plano.get(k), list) else ([plano[k], val] if k in plano else val)
    return tipo or "form", plano


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(1)
    if not config.ARQ_SESSAO.exists():
        print("Sem sessão salva. Abra a ferramenta e entre no Ahgora primeiro.")
        sys.exit(1)
    m = sys.argv[1].strip()
    url = ficha._url_da_ficha(ClienteAhgora(), m)
    barrados = []
    travado = {"sim": False}       # só trava depois que a ficha abre (o login precisa enviar dados)

    with sync_playwright() as p:
        navegador = abrir_navegador(p, visivel=True)
        # se apresenta igual ao navegador em que você entrou no Ahgora (senão o site pode
        # achar que é outro computador e pedir login de novo)
        ua = config.ARQ_USER_AGENT.read_text(encoding="utf-8").strip() if config.ARQ_USER_AGENT.exists() else ""
        contexto = navegador.new_context(locale="pt-BR", timezone_id="America/Sao_Paulo",
                                         viewport={"width": 1400, "height": 900},
                                         storage_state=str(config.ARQ_SESSAO),
                                         **({"user_agent": ua.replace("HeadlessChrome", "Chrome")} if ua else {}))

        def interceptar(rota):
            req = rota.request
            if travado["sim"] and req.method not in ("GET", "HEAD", "OPTIONS"):
                barrados.append(req)          # ficha aberta: NADA que altera passa, para site NENHUM
                return rota.abort()
            return rota.continue_()

        contexto.route("**/*", interceptar)
        pg = contexto.new_page()
        pg.goto(url, wait_until="networkidle", timeout=60000)
        print(f"página aberta: {urlsplit(pg.url).path}")
        campo = pg.locator(f'[name="{CAMPO}"]')
        if campo.count() == 0:
            print("O Ahgora pediu login nessa janela. Entre por ela (e-mail e senha); espero até 3 minutos.")
            fim = time.time() + 180
            ultima_ida = 0.0
            while time.time() < fim and campo.count() == 0:
                caminho = urlsplit(pg.url).path.lower()
                fora_do_login = not any(x in caminho for x in ("email", "login", "senha", "password", "auth"))
                if fora_do_login and time.time() - ultima_ida > 10:   # entrou: volta para a ficha
                    ultima_ida = time.time()
                    try:
                        pg.goto(url, wait_until="networkidle", timeout=60000)
                    except Exception:
                        pass
                pg.wait_for_timeout(2000)
            if campo.count() == 0:
                print(f"A ficha não abriu (página atual: {urlsplit(pg.url).path}). Me mande esta saída.")
                navegador.close()
                return
            print("login ok, ficha aberta")
        travado["sim"] = True
        pg.wait_for_timeout(1500)
        antes = pg.evaluate(PEGAR_CAMPOS)
        print(f"ficha aberta: {len(antes)} campos na página")
        print(f"campo da senha: {'achado' if campo.count() else 'NÃO achado'}"
              + (f", visível: {campo.first.is_visible()}" if campo.count() else ""))
        if not campo.count():
            return
        try:
            campo.first.scroll_into_view_if_needed(timeout=5000)
            campo.first.fill(SENHA, timeout=5000)
            print("escrevi a senha padrão no campo: ok")
        except Exception as erro:
            print(f"não consegui escrever no campo ({type(erro).__name__}); tentando à força")
            campo.first.evaluate("(e, v) => { e.value = v; e.dispatchEvent(new Event('input', {bubbles:true})); e.dispatchEvent(new Event('change', {bubbles:true})); }", SENHA)

        candidatos = []
        for sel in ["button", "input[type=submit]", "input[type=button]", "a"]:
            for i in range(pg.locator(sel).count()):
                b = pg.locator(sel).nth(i)
                texto = (b.inner_text() if sel in ("button", "a") else b.get_attribute("value") or "").strip()
                if re.fullmatch(r"(?i)salvar.{0,20}", texto) and b.is_visible():
                    candidatos.append((texto, b))
        print(f"botões 'Salvar' visíveis: {[t for t, _ in candidatos] or 'nenhum'}")
        if not candidatos:
            return
        candidatos[0][1].click(timeout=10000)
        pg.wait_for_timeout(5000)
        navegador.close()

    print(f"\npedidos de gravação que o site TENTOU mandar (todos bloqueados): {len(barrados)}")
    for req in barrados:
        tipo, campos = _campos_do_pedido(req)
        print(f"- {req.method} {urlsplit(req.url).path}  ({tipo}, {len(campos)} campos)")
        if not campos:
            continue
        print(f"  senha ia junto como 1234567: {'SIM' if campos.get(CAMPO) == SENHA else 'não'}")
        mudariam = sorted(k for k in campos if k in antes and k != CAMPO and campos[k] != antes[k])
        so_no_pedido = sorted(k for k in campos if k not in antes)
        faltando = sorted(k for k in antes if k not in campos)
        print(f"  outros campos que MUDARIAM: {mudariam or 'nenhum'}")
        print(f"  campos que só existem no envio (o script da página põe): {so_no_pedido or 'nenhum'}")
        print(f"  campos da página que NÃO iriam: {faltando or 'nenhum'}")
    print("\nNada foi salvo no Ahgora. Pode me mandar tudo acima (só nomes de campos, sem valores).")


if __name__ == "__main__":
    main()
