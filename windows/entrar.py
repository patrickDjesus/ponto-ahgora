"""Abre o navegador para login no Ahgora e salva a sessão.

Se você salvou usuário/senha/empresa em Configurações, os campos são
PREENCHIDOS sozinhos. Captcha (se aparecer) continua sendo com você.
Se algum campo não for reconhecido, é só completar na mão.

Uso direto:  python entrar.py
"""
import sys
import time

from playwright.sync_api import sync_playwright

from ahgora import config, credenciais
from ahgora.sessao import OK, abrir_navegador, checar_sessao, novo_contexto, salvar_sessao

DEZ_MINUTOS = 10 * 60


def _preencher(pagina, campo, valor):
    """Preenche um campo visível e vazio. Devolve True se preencheu."""
    try:
        if campo.count() == 0 or not campo.first.is_visible() or campo.first.input_value():
            return False
        campo.first.fill(valor)
        return True
    except Exception:
        return False


def _tentar_preencher(pagina, cred, feitos):
    """Olha a tela atual e preenche o que reconhecer (cada coisa uma vez por tela)."""
    tela = pagina.url.split("?")[0]
    preencheu = False

    if cred["senha"] and (tela, "senha") not in feitos:
        if _preencher(pagina, pagina.locator("input[type=password]"), cred["senha"]):
            feitos.add((tela, "senha")); preencheu = True

    if cred["empresa"] and (tela, "empresa") not in feitos:
        campo = pagina.locator("input[name*=company i], input[id*=company i], input[placeholder*=empresa i], "
                               "input[name*=empresa i], input[placeholder*=company i]")
        if _preencher(pagina, campo, cred["empresa"]):
            feitos.add((tela, "empresa")); preencheu = True
        else:
            # tela com lista de empresas: clica na que tem o código
            try:
                opcao = pagina.get_by_text(cred["empresa"], exact=False)
                if opcao.count() and opcao.first.is_visible():
                    opcao.first.click(); feitos.add((tela, "empresa"))
                    return
            except Exception:
                pass

    if cred["usuario"] and (tela, "usuario") not in feitos:
        campo = pagina.locator("input[type=email], input[name*=email i], input[name*=user i], "
                               "input[name*=login i], input[autocomplete=username]")
        if _preencher(pagina, campo, cred["usuario"]):
            feitos.add((tela, "usuario")); preencheu = True

    if preencheu:
        try:
            pagina.keyboard.press("Enter")
        except Exception:
            pass


def main():
    cred = credenciais.obter()
    tem_dados = bool(cred["usuario"] or cred["senha"])
    with sync_playwright() as p:
        navegador = abrir_navegador(p, visivel=True)
        contexto = novo_contexto(navegador)
        pagina = contexto.new_page()
        try:
            pagina.goto(config.URL_BASE)
            print(">> Faça o login na janela que abriu." + (" Vou preencher o que eu reconhecer." if tem_dados else ""))
            feitos, fim = set(), time.time() + DEZ_MINUTOS
            while not pagina.url.startswith(config.URL_BASE + "/"):
                if time.time() > fim:
                    raise TimeoutError
                if tem_dados:
                    _tentar_preencher(pagina, cred, feitos)
                pagina.wait_for_timeout(800)
            if checar_sessao(pagina) != OK:
                print("❌ Não consegui confirmar o login.")
                return 1
            salvar_sessao(contexto)
            print("✅ Login feito e sessão salva.")
            return 0
        except Exception as erro:
            print(f"❌ Login não concluído ({type(erro).__name__}). O navegador foi fechado?")
            return 1
        finally:
            try:
                navegador.close()
            except Exception:
                pass


if __name__ == "__main__":
    sys.exit(main())
