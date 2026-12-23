"""Confirma, com o navegador invisível, se a sessão salva ainda vale.

Uso:  python checar_sessao.py
"""
import sys

from playwright.sync_api import sync_playwright

from ahgora import config
from ahgora.sessao import (DESCONHECIDA, EXPIRADA, OK, abrir_navegador,
                           checar_sessao, novo_contexto, salvar_print)


def main():
    if not config.ARQ_SESSAO.exists():
        print("Nenhuma sessão salva ainda. Rode primeiro: python explorar.py")
        return 1

    with sync_playwright() as p:
        navegador = abrir_navegador(p, visivel=False)
        pagina = novo_contexto(navegador).new_page()
        try:
            resultado = checar_sessao(pagina)
            if resultado == OK:
                print("✅ Sessão OK: dá pra usar sem logar de novo.")
            elif resultado == EXPIRADA:
                print("⏰ Sessão expirada. Rode de novo: python explorar.py")
            else:
                caminho = salvar_print(pagina, "tela_desconhecida")
                print(f"⚠️  Tela inesperada. Print salvo em {caminho.relative_to(config.RAIZ)}")
        except Exception as erro:
            resultado = DESCONHECIDA
            print(f"❌ Erro ao checar sessão: {type(erro).__name__}: {erro}")
            try:
                salvar_print(pagina, "erro_checar_sessao")
            except Exception:
                pass
        finally:
            navegador.close()
    return 0 if resultado == OK else 1


if __name__ == "__main__":
    sys.exit(main())
