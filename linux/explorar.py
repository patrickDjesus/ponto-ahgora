"""ETAPA (a): login manual + gravação (mascarada) das requisições.

Uso:  python explorar.py
1. Abre um Chromium visível.
2. Você faz login e o fluxo uma vez (veja o README).
3. Quando terminar, volte ao terminal e aperte ENTER.
   A sessão é salva em sessao/state.json e o log em logs/rede_*.jsonl.
"""
import json
import select
import sys
from datetime import datetime

from playwright.sync_api import sync_playwright

from ahgora import config
from ahgora.rede import (TIPOS_INTERESSANTES, eh_do_ahgora, mascarar_url,
                         resumir_resposta)
from ahgora.sessao import abrir_navegador, novo_contexto, salvar_sessao


def main():
    config.PASTA_LOGS.mkdir(mode=0o700, exist_ok=True)
    arq_log = config.PASTA_LOGS / f"rede_{datetime.now():%Y%m%d_%H%M%S}.jsonl"
    total = 0

    with sync_playwright() as p, open(arq_log, "w", encoding="utf-8") as log:
        navegador = abrir_navegador(p, visivel=True)
        contexto = novo_contexto(navegador)
        pagina = contexto.new_page()

        def escrever(registro):
            nonlocal total
            registro["hora"] = datetime.now().strftime("%H:%M:%S")
            log.write(json.dumps(registro, ensure_ascii=False) + "\n")
            log.flush()
            total += 1

        def ao_responder(resposta):
            if (resposta.request.resource_type in TIPOS_INTERESSANTES
                    and eh_do_ahgora(resposta.url)):
                escrever(resumir_resposta(resposta))

        def ao_navegar(frame):
            if frame == frame.page.main_frame:
                escrever({"navegou_para": mascarar_url(frame.url)})

        contexto.on("response", ao_responder)
        pagina.on("framenavigated", ao_navegar)

        pagina.goto(config.URL_BASE)
        print("\n>> Navegador aberto. Faça o login e o fluxo combinado.")
        print(">> Quando terminar, volte AQUI e aperte ENTER (não feche o navegador antes!).\n")

        # Por que não usar input()? Porque no Playwright "síncrono" os eventos
        # (as respostas que queremos gravar) só são processados enquanto
        # chamamos funções dele. Então ficamos num laço curto que dá tempo
        # pro Playwright trabalhar e, ao mesmo tempo, olha se você apertou ENTER.
        navegador_fechado = False
        while True:
            if select.select([sys.stdin], [], [], 0)[0]:
                sys.stdin.readline()
                break
            try:
                pagina.wait_for_timeout(300)
            except Exception:
                navegador_fechado = True
                break

        if navegador_fechado:
            print("!! O navegador foi fechado antes do ENTER: a sessão NÃO foi salva.")
        else:
            salvar_sessao(contexto)
            print(f"OK: sessão salva em {config.ARQ_SESSAO.relative_to(config.RAIZ)}")
            navegador.close()

    print(f"OK: {total} eventos gravados em {arq_log.relative_to(config.RAIZ)}")
    print("Dê uma olhada no arquivo antes de me mandar: não deve ter nenhum nome nem número real.")


if __name__ == "__main__":
    main()
