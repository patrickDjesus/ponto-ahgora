"""Troca UM campo da ficha do Ahgora pela própria página (reset de senha, cadastro de e-mail).

Por que pela janela: o "Salvar" da ficha manda a ficha INTEIRA, montada pelo script da página.
Clicando como uma pessoa, é a própria página que monta tudo; a ferramenta só confere.

Travas (qualquer uma falhando = nada é salvo):
1. A ficha aberta tem que ser da matrícula pedida e ter nome.
2. Antes do Salvar, tudo que altera algo é barrado (envios, links, troca de página).
3. No Salvar, o envio é EXAMINADO: só passa se a senha for a padrão e nenhum outro campo mudar.
4. Depois, a ficha é aberta de novo e conferida (senha padrão, resto igual).

Roda separado da ferramenta (como o login): python -m ahgora.reset_senha MATRICULA
A última linha da saída é RESULTADO: {json}. Nenhum valor da ficha é impresso ou gravado.
"""
import json
import re
import sys
import time
from urllib.parse import parse_qsl, urlsplit

from playwright.sync_api import sync_playwright

from . import config, ficha
from .cliente import ClienteAhgora
from .sessao import abrir_navegador, salvar_sessao

CAMPO = ficha.CAMPO_SENHA
MD5 = ficha.CAMPO_SENHA_MD5
IGNORAR = {CAMPO, MD5, "akey"}          # campos que podem mudar no reset
ESPERA_LOGIN = 5 * 60

PEGAR_CAMPOS = """() => {
  const v = {};
  for (const e of document.querySelectorAll('input[name], select[name], textarea[name]')) {
    if ((e.type === 'checkbox' || e.type === 'radio') && !e.checked) continue;
    if (e.type === 'file') continue;
    const n = e.name; v[n] = n in v ? [].concat(v[n], e.value) : e.value;
  }
  return v;
}"""


class Parou(Exception):
    pass


def _mesmo(a, b):
    """Igual de verdade? Ignora só formatação (pontos, traços, barras, espaços): a página pode
    mostrar 000.000.000-00 e mandar 00000000000. Números e letras têm que ser os mesmos."""
    if isinstance(a, list) or isinstance(b, list):
        a, b = a if isinstance(a, list) else [a], b if isinstance(b, list) else [b]
        return len(a) == len(b) and all(_mesmo(x, y) for x, y in zip(a, b))
    limpa = lambda v: re.sub(r"[^0-9A-Za-zÀ-ÿ]", "", str(v or "")).lower()
    return limpa(a) == limpa(b)


def _nomes(campos):
    """Só o nome curto do campo (ex.: dados[dados][cpf] -> cpf). Nunca o valor."""
    curto = lambda k: ([x for x in re.findall(r"\[([^\]]*)\]", k) if x] or [k])[-1]
    return ", ".join(curto(k) for k in campos[:8])


def _url_e_cliente(matricula):
    cli = None
    try:
        cli = ClienteAhgora()
        return ficha._url_da_ficha(cli, matricula), cli
    except Exception:
        return f"{config.URL_BASE}/funcionarios/edita/?matric={matricula}", cli


def _sessao_viva(cli):
    """O login que a FERRAMENTA está usando agora, no formato do navegador.

    O arquivo de sessão guarda a validade antiga dos cookies: o navegador acharia que venceu e
    pediria login. Aqui vão os valores atuais (renovados pelo Ahgora) e sem a validade velha."""
    estado = json.loads(config.ARQ_SESSAO.read_text(encoding="utf-8"))
    atuais = {(c.name, c.domain): c.value for c in cli.http.cookies} if cli else {}
    for c in estado.get("cookies", []):
        c["value"] = atuais.get((c["name"], c.get("domain", "")), c["value"])
        c["expires"] = -1                         # vale enquanto o navegador estiver aberto
    return estado


def _abrir(p, url, estado, visivel):
    navegador = abrir_navegador(p, visivel=visivel)
    opcoes = {"locale": "pt-BR", "timezone_id": "America/Sao_Paulo", "viewport": {"width": 1400, "height": 900},
              "storage_state": estado}
    if not visivel:
        # o navegador escondido se identifica como "HeadlessChrome": usa a identidade normal
        tmp = navegador.new_page()
        ua = tmp.evaluate("navigator.userAgent").replace("HeadlessChrome", "Chrome")
        tmp.close()
        opcoes["user_agent"] = ua
    contexto = navegador.new_context(**opcoes)
    pg = contexto.new_page()
    pg.goto(url, wait_until="networkidle", timeout=60000)
    return navegador, contexto, pg


def _envio(req):
    corpo = req.post_data or ""
    plano = {}
    for k, v in parse_qsl(corpo, keep_blank_values=True):
        plano[k] = plano[k] + [v] if isinstance(plano.get(k), list) else ([plano[k], v] if k in plano else v)
    return plano


def _esperar_login(pg, campo):
    """O Ahgora pediu login: a pessoa entra pela janela. Não mexemos em nada até ela terminar
    (quando aparece o menu da ferramenta do Ahgora, fora das telas de login)."""
    fim = time.time() + ESPERA_LOGIN
    while time.time() < fim:
        if campo.count():
            return True
        caminho = urlsplit(pg.url).path.lower()
        na_tela_de_login = any(x in caminho for x in ("email", "login", "senha", "password", "auth", "empresa", "company"))
        try:
            menu = pg.locator('a[href*="/funcionarios"]').count() > 0
        except Exception:
            menu = False
        if menu and not na_tela_de_login:
            return True
        pg.wait_for_timeout(2000)
    return False


CAMPO_EMAIL = "dados[dados][email]"


TEXTO_PERTO = """(e) => {
  // o rótulo DESTA caixinha: <label for=...>, o <label> em volta, ou o 1º texto logo depois dela
  if (e.id) { const l = document.querySelector('label[for="' + e.id + '"]'); if (l && l.innerText.trim()) return l.innerText.trim().slice(0, 200); }
  const envolta = e.closest('label'); if (envolta && envolta.innerText.trim()) return envolta.innerText.trim().slice(0, 200);
  let n = e;
  for (let i = 0; i < 6 && n; i++, n = n.parentElement) {
    for (let irmao = n.nextElementSibling; irmao; irmao = irmao.nextElementSibling) {
      const t = (irmao.innerText || "").trim();
      if (t) return t.slice(0, 200);
    }
  }
  return "";
}"""


def _editar(matricula, alvo, valor, ignorar, revelar=False, so_se_vazio=False, o_que="o campo", esperado=None,
            marcar_rotulo=None):
    """marcar_rotulo: o alvo é uma CAIXINHA; só marca se o texto ao lado dela bater com esse padrão."""
    """Troca UM campo da ficha (alvo) para valor, pela página do Ahgora, com todas as travas."""
    m = ficha._matricula_ok(matricula)
    url, cli = _url_e_cliente(m)
    estado = {"liberar_salvar": False, "envio_ok": None, "motivo": "", "salvou": False}

    with sync_playwright() as p:
        # 1º sem janela, com o login da ferramenta; só se o Ahgora pedir login abre a janela
        navegador, contexto, pg = _abrir(p, url, _sessao_viva(cli), visivel=False)
        campo = pg.locator(f'[name="{alvo}"]')
        if not campo.count():
            navegador.close()
            print("O Ahgora pediu login: abrindo a janela.", flush=True)
            navegador, contexto, pg = _abrir(p, url, _sessao_viva(cli), visivel=True)
            campo = pg.locator(f'[name="{alvo}"]')
        try:
            if not campo.count():
                print("O Ahgora pediu login: entre pela janela que abriu.", flush=True)
                if not _esperar_login(pg, campo):
                    raise Parou("O login não foi concluído a tempo. Nada foi alterado.")
                salvar_sessao(contexto)          # aproveita o login novo também na ferramenta
                pg.goto(url, wait_until="networkidle", timeout=60000)
                if not campo.count():
                    raise Parou("A ficha não abriu depois do login. Nada foi alterado.")

            antes = pg.evaluate(PEGAR_CAMPOS)
            if str(antes.get("dados[dados][matricula]") or "").strip() != m or not str(antes.get("dados[dados][nome]") or "").strip():
                raise Parou("A ficha que abriu não é dessa matrícula. Nada foi alterado.")
            if marcar_rotulo:
                # caixinha: confere pelo TEXTO ao lado que é mesmo a do app (a ficha tem várias parecidas)
                perto = campo.first.evaluate(TEXTO_PERTO)
                if not re.search(marcar_rotulo, perto or ""):
                    raise Parou(f"Não tenho certeza que essa é a opção de {o_que} na ficha. Nada foi alterado.")
                valor = campo.first.get_attribute("value") or "on"
            if antes.get(alvo) == valor:
                return {"ja_estava": True}
            if so_se_vazio and str(antes.get(alvo) or "").strip():
                raise Parou(f"Essa pessoa já tem {o_que} cadastrado no Ahgora. Nada foi alterado.")
            if esperado is not None and str(antes.get(alvo) or "").strip().lower() != esperado.strip().lower():
                raise Parou(f"{o_que.capitalize()} mudou no Ahgora desde que você pesquisou. "
                            "Nada foi alterado: pesquise de novo e confira.")

            # --- daqui pra frente, nada que altera passa (só o Salvar conferido) ---
            def interceptar(rota):
                req = rota.request
                caminho = urlsplit(req.url).path
                eh_salvar = req.method == "POST" and caminho.rstrip("/").endswith("/funcionarios/edita/ajax")
                if eh_salvar and estado["liberar_salvar"] and estado["envio_ok"] is None:
                    envio = _envio(req)
                    mudariam = sorted(k for k in envio if k in antes and k not in ignorar and not _mesmo(envio[k], antes[k]))
                    if envio.get(alvo) != valor:
                        estado.update(envio_ok=False, motivo=f"{o_que} não ia com o valor pedido")
                    elif str(envio.get("dados[dados][matricula]") or "") != m:
                        estado.update(envio_ok=False, motivo="o envio era de outra matrícula")
                    elif mudariam:
                        estado.update(envio_ok=False, motivo=f"{len(mudariam)} outro(s) campo(s) iam mudar ({_nomes(mudariam)})")
                    else:
                        estado["envio_ok"] = True
                        return rota.continue_()          # ÚNICO pedido que altera algo e passa
                    return rota.abort()
                perigoso = (req.method not in ("GET", "HEAD", "OPTIONS")
                            or (req.is_navigation_request() and req.frame == pg.main_frame)
                            or re.search(r"(?i)senha|password|reset|redefin", caminho))
                if perigoso:
                    return rota.abort()
                return rota.continue_()

            contexto.route("**/*", interceptar)

            # mostra o campo (a senha fica escondida atrás de "...Alterar?")
            if revelar and not campo.first.is_visible():
                for sel in ["a", "button", "span", "label"]:
                    for i in range(min(pg.locator(sel).count(), 400)):
                        b = pg.locator(sel).nth(i)
                        try:
                            texto = " ".join((b.inner_text() or "").split())
                            href = (b.get_attribute("href") or "").strip() if sel == "a" else ""
                            if (re.search(r"(?i)senha", texto) and re.search(r"(?i)alterar", texto) and b.is_visible()
                                    and not (href and not href.startswith(("#", "javascript")))):
                                b.click(timeout=5000)
                                pg.wait_for_timeout(1200)
                        except Exception:
                            continue
                        if campo.first.is_visible():
                            break
                    if campo.first.is_visible():
                        break
            if marcar_rotulo:
                try:
                    campo.first.check(timeout=5000)
                except Exception:
                    try:
                        campo.first.check(timeout=5000, force=True)      # caixinha estilizada (escondida)
                    except Exception:
                        pass
                if not campo.first.is_checked():
                    raise Parou(f"Não consegui marcar {o_que} nessa ficha. Nada foi alterado.")
            else:
                if not campo.first.is_visible():
                    raise Parou(f"Não achei onde trocar {o_que} nessa ficha. Nada foi alterado.")
                campo.first.fill(valor, timeout=5000)

            salvar = None
            for sel in ["button", "input[type=submit]", "input[type=button]"]:
                for i in range(pg.locator(sel).count()):
                    b = pg.locator(sel).nth(i)
                    texto = (b.inner_text() if sel == "button" else b.get_attribute("value") or "").strip()
                    if re.fullmatch(r"(?i)salvar", texto) and b.is_visible():
                        salvar = b
                        break
                if salvar:
                    break
            if salvar is None:
                raise Parou("Não achei o botão Salvar. Nada foi alterado.")

            estado["liberar_salvar"] = True
            respostas = []
            pg.on("response", lambda r: respostas.append(r) if r.request.method == "POST"
                  and urlsplit(r.url).path.rstrip("/").endswith("/funcionarios/edita/ajax") else None)
            salvar.click(timeout=10000)
            fim = time.time() + 30
            while time.time() < fim and (estado["envio_ok"] is None or (estado["envio_ok"] and not respostas)):
                pg.wait_for_timeout(300)
            if estado["envio_ok"] is False:
                raise Parou(f"Envio barrado: {estado['motivo']}. Nada foi alterado.")
            if estado["envio_ok"] is None:
                raise Parou("O Salvar não enviou nada. Nada foi alterado.")
            if not respostas:
                raise Parou("O Ahgora não respondeu ao salvamento. Confira a ficha.")
            r = respostas[0]
            if r.status != 200:
                raise Parou(f"O Ahgora não confirmou o salvamento (resposta {r.status}). Confira a ficha.")
            try:
                corpo = r.json()
            except Exception:
                corpo = {}
            if isinstance(corpo, dict) and (corpo.get("error") is True or corpo.get("erro")):
                raise Parou("O Ahgora recusou o salvamento. Confira a ficha.")
            estado["salvou"] = True

            # --- conferência: abre a ficha de novo (só leitura) ---
            contexto.unroute("**/*")
            pg.wait_for_timeout(1500)
            pg.goto(url, wait_until="networkidle", timeout=60000)
            depois = pg.evaluate(PEGAR_CAMPOS)
            mudou = sorted(k for k in antes if k not in ignorar and not _mesmo(antes.get(k), depois.get(k)))   # mudou ou sumiu
            return {"ja_estava": False, "conferido": depois.get(alvo) == valor,
                    "outros_mudaram": len(mudou), "campos_mudaram": _nomes(mudou)}
        except Parou:
            raise
        except Exception as erro:
            if estado["salvou"]:
                raise Parou(f"{o_que.capitalize()} foi salvo, mas não consegui conferir depois. Confira a ficha.") from erro
            raise Parou(f"Algo deu errado antes de salvar ({type(erro).__name__}). Nada foi alterado.") from erro
        finally:
            try:
                navegador.close()
            except Exception:
                pass


def resetar(matricula):
    """Senha do My Ahgora de volta para a padrão."""
    r = _editar(matricula, CAMPO, config.SENHA_PADRAO, IGNORAR, revelar=True, o_que="a senha")
    if "conferido" in r:
        r["conferido_padrao"] = r.pop("conferido")
    return r


CAMPO_APP = "dados[dados][permitido_batida_mobile]"
ROTULO_APP = r"(?i)^\W*(app\s+)?meu\s+registro\s+de\s+ponto|my\s*ahgora"


def ativar_app(matricula):
    """Liga o My Ahgora (App Meu Registro de Ponto) na ficha."""
    return _editar(matricula, CAMPO_APP, None, {CAMPO_APP, "akey"}, o_que="o app My Ahgora",
                   marcar_rotulo=ROTULO_APP)


EMAIL_OK = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")


def cadastrar_email(matricula, email, antigo=None):
    """Sem antigo: cadastra SÓ se a ficha estiver sem e-mail.
    Com antigo: corrige o e-mail, SÓ se o que está no Ahgora ainda for esse antigo (o que você viu na tela)."""
    email = str(email or "").strip()
    if len(email) > 120 or not EMAIL_OK.fullmatch(email):
        raise Parou("E-mail inválido. Confira e tente de novo.")
    if antigo is not None:
        if not str(antigo).strip():
            raise Parou("Faltou o e-mail atual. Pesquise de novo.")
        if str(antigo).strip().lower() == email.lower():
            raise Parou("É o mesmo e-mail que já está cadastrado. Nada foi alterado.")
        return _editar(matricula, CAMPO_EMAIL, email, {CAMPO_EMAIL, "akey"}, o_que="o e-mail", esperado=str(antigo))
    return _editar(matricula, CAMPO_EMAIL, email, {CAMPO_EMAIL, "akey"}, so_se_vazio=True, o_que="o e-mail")


def main(argv=None):
    """MATRICULA (reseta a senha), MATRICULA --email NOVO (cadastra) ou MATRICULA --email NOVO --antigo ATUAL (corrige)."""
    argv = argv if argv is not None else sys.argv[1:]
    try:
        if len(argv) >= 2 and argv[1] == "--ativar-app":
            r = {"ok": True, **ativar_app(argv[0])}
        elif len(argv) >= 3 and argv[1] == "--email":
            antigo = argv[4] if len(argv) >= 5 and argv[3] == "--antigo" else None
            r = {"ok": True, **cadastrar_email(argv[0], argv[2], antigo)}
        else:
            r = {"ok": True, **resetar(argv[0])}
    except Parou as erro:
        r = {"ok": False, "erro": str(erro)}
    except Exception as erro:
        r = {"ok": False, "erro": f"Erro inesperado ({type(erro).__name__})."}
    print("RESULTADO: " + json.dumps(r, ensure_ascii=False), flush=True)
    return 0 if r["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
