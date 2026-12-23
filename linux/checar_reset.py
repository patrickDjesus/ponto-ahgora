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
from urllib.parse import parse_qsl, urlsplit

from playwright.sync_api import sync_playwright

from ahgora import config, ficha
from ahgora.cliente import ClienteAhgora
from ahgora.sessao import abrir_navegador, novo_contexto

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
        # janela IGUAL à do "Entrar agora" da ferramenta (sem disfarce e sem interceptar nada no login)
        navegador = abrir_navegador(p, visivel=True)
        contexto = novo_contexto(navegador)

        def interceptar(rota):
            req = rota.request
            if travado["sim"]:
                perigoso = (req.method not in ("GET", "HEAD", "OPTIONS")                 # envio de dados
                            or (req.is_navigation_request() and req.frame == pg.main_frame)  # trocar de página
                            or re.search(r"(?i)senha|password|reset|redefin", urlsplit(req.url).path))
                if perigoso:
                    barrados.append(req)      # ficha aberta: NADA que altera passa, para site NENHUM
                    return rota.abort()
            return rota.continue_()

        pg = contexto.new_page()
        pg.goto(url, wait_until="networkidle", timeout=60000)
        print(f"página aberta: {urlsplit(pg.url).path}")
        campo = pg.locator(f'[name="{CAMPO}"]')
        if campo.count() == 0:
            print("O Ahgora pediu login nessa janela. Entre por ela até o fim (e-mail, senha,")
            print("código da empresa...). Não vou mexer na janela enquanto isso.")
            input(">> Quando terminar de entrar, aperte ENTER aqui no terminal: ")
            pg.goto(url, wait_until="networkidle", timeout=60000)
            if campo.count() == 0:
                print(f"A ficha não abriu (página atual: {urlsplit(pg.url).path}). Me mande esta saída.")
                navegador.close()
                return
            print("login ok, ficha aberta")
        # SÓ AGORA, com a ficha aberta, começa a vigiar: daqui pra frente nada que altera passa
        travado["sim"] = True
        contexto.route("**/*", interceptar)
        pg.wait_for_timeout(1500)
        antes = pg.evaluate(PEGAR_CAMPOS)
        print(f"ficha aberta: {len(antes)} campos na página")
        # trava: a ficha aberta TEM que ser da matrícula pedida (nunca uma ficha vazia/de outra pessoa)
        mat_na_ficha = str(antes.get("dados[dados][matricula]") or "").strip()
        nome_na_ficha = str(antes.get("dados[dados][nome]") or "").strip()
        if mat_na_ficha != m or not nome_na_ficha:
            print("PAREI: a ficha que abriu NÃO é da matrícula pedida (ou está vazia). Nada foi feito.")
            print("Rode de novo (se pedir login, entre e aperte ENTER: eu abro a ficha certa).")
            navegador.close()
            return
        print("ficha da matrícula pedida: confere")
        md5 = ficha.CAMPO_SENHA_MD5
        print(f"senha hoje: {'preenchida (padrão?)' if antes.get(CAMPO) else 'vazia (guardada embaralhada)'}; "
              f"marcação de embaralhada ({md5}): {antes.get(md5, '(não existe)')!r}")
        if not campo.first.is_visible():
            # na ficha, o campo da senha só aparece depois de clicar em algo (ex.: "Alterar senha")
            opcoes = []
            for sel in ["button", "a", "label", "span", "input[type=button]", "input[type=checkbox]"]:
                for i in range(min(pg.locator(sel).count(), 400)):
                    b = pg.locator(sel).nth(i)
                    try:
                        texto = (b.get_attribute("value") if sel.startswith("input") else b.inner_text()) or ""
                        texto = " ".join(texto.split())[:60]
                        href = (b.get_attribute("href") or "").strip() if sel == "a" else ""
                        leva_pra_outra_pagina = href and not href.startswith(("#", "javascript"))
                        if re.search(r"(?i)senha|password", texto) and b.is_visible() and not leva_pra_outra_pagina:
                            opcoes.append((sel, texto, b))
                    except Exception:
                        pass
            print(f"botões/opções com 'senha' na ficha: {[f'{sel}: {t}' for sel, t, _ in opcoes] or 'nenhum'}")
            for sel, texto, b in opcoes:
                try:
                    b.click(timeout=5000)
                    pg.wait_for_timeout(1200)
                except Exception:
                    continue
                if campo.first.is_visible():
                    print(f"cliquei em '{texto}': o campo da senha apareceu")
                    break
            depois_clique = pg.evaluate(PEGAR_CAMPOS)
            if depois_clique.get(md5) != antes.get(md5):
                print(f"ao clicar, a marcação de embaralhada mudou: {antes.get(md5)!r} -> {depois_clique.get(md5)!r}")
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

    print(f"\npedidos que o site TENTOU mandar (todos bloqueados): {len(barrados)}, "
          f"da ficha: {sum('/funcionarios' in urlsplit(r.url).path for r in barrados)}")
    for req in barrados:
        if "/funcionarios" not in urlsplit(req.url).path:
            continue                         # estatística de uso do site (/collect etc.): não interessa
        tipo, campos = _campos_do_pedido(req)
        print(f"- {req.method} {urlsplit(req.url).path}  ({tipo}, {len(campos)} campos)")
        if not campos:
            continue
        print(f"  senha ia junto como 1234567: {'SIM' if campos.get(CAMPO) == SENHA else 'não'}")
        print(f"  marcação de embaralhada no envio ({ficha.CAMPO_SENHA_MD5}): {campos.get(ficha.CAMPO_SENHA_MD5, '(não vai)')!r}")
        mudariam = sorted(k for k in campos if k in antes and k != CAMPO and campos[k] != antes[k])
        so_no_pedido = sorted(k for k in campos if k not in antes)
        faltando = sorted(k for k in antes if k not in campos)
        print(f"  outros campos que MUDARIAM: {mudariam or 'nenhum'}")
        print(f"  campos que só existem no envio (o script da página põe): {so_no_pedido or 'nenhum'}")
        print(f"  campos da página que NÃO iriam: {faltando or 'nenhum'}")
    print("\nNada foi salvo no Ahgora. Pode me mandar tudo acima (só nomes de campos, sem valores).")


if __name__ == "__main__":
    main()
