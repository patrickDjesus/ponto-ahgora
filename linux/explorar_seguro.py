"""Gravador SEGURO: descobre como o site do Ahgora faz uma ação SEM deixar ela acontecer.

Uso:  .venv/bin/python explorar_seguro.py
      (para deixar passar uma ação de LEITURA, ex. "ver a face":
       LIBERAR=palavra .venv/bin/python explorar_seguro.py)

Como funciona:
- Abre o navegador já logado (usa a sessão da ferramenta).
- Começa no modo NAVEGAR: TUDO que altera é bloqueado. Só passam as leituras
  conhecidas (lista de funcionários, localizações) e o que for GET (ex.: ver a face).
- Antes de clicar em "resetar", digite  t  + ENTER no terminal: modo TRAVADO.
  Aí QUALQUER pedido que altere algo (POST/PUT/PATCH/DELETE) é gravado e bloqueado:
  nunca chega no Ahgora. O site mostra erro e nada muda.
- Para terminar: ENTER (com a linha vazia).

O log (logs/seguro_*.jsonl) não guarda imagens de rosto nem textos longos:
só o endereço, o tipo do pedido e o formato dos dados (com valores disfarçados).
"""
import json
import os
import select
import sys
from datetime import datetime

from playwright.sync_api import sync_playwright

from ahgora import config
from ahgora.rede import (TIPOS_INTERESSANTES, eh_do_ahgora, estrutura_corpo_req,
                         mascarar_url, resumir_resposta)
from ahgora.sessao import abrir_navegador, novo_contexto

LIBERAR = [p.strip().lower() for p in os.getenv("LIBERAR", "").split(",") if p.strip()]
METODOS_QUE_MUDAM = {"POST", "PUT", "PATCH", "DELETE"}
# Lista de LIBERADOS (só leitura, já vistos no site). TODO o resto que altera é bloqueado,
# mesmo no modo NAVEGAR. (Antes era o contrário e um reset de face passou: nunca mais.)
LEITURAS_CONHECIDAS = ("/funcionarios/tabela", "/localizacoes/getlocations")
modo = {"travado": False}


def encurtar(valor):
    """Troca textos enormes (ex.: foto em base64) por um aviso com o tamanho."""
    if isinstance(valor, str) and len(valor) > 200:
        return f"(texto longo: {len(valor)} caracteres — não gravado)"
    if isinstance(valor, dict):
        return {k: encurtar(v) for k, v in valor.items()}
    if isinstance(valor, list):
        return [encurtar(v) for v in valor]
    return valor


def main():
    if not config.ARQ_SESSAO.exists():
        print("!! Sem sessão salva. Abra a ferramenta e faça o login primeiro (Configurações > Entrar agora).")
        sys.exit(1)
    config.PASTA_LOGS.mkdir(mode=0o700, exist_ok=True)
    arq_log = config.PASTA_LOGS / f"seguro_{datetime.now():%Y%m%d_%H%M%S}.jsonl"
    bloqueados = 0

    with sync_playwright() as p, open(arq_log, "w", encoding="utf-8") as log:
        navegador = abrir_navegador(p, visivel=True)
        contexto = novo_contexto(navegador)   # já carrega a sessão salva
        pagina = contexto.new_page()

        def escrever(registro):
            registro["hora"] = datetime.now().strftime("%H:%M:%S")
            log.write(json.dumps(encurtar(registro), ensure_ascii=False) + "\n")
            log.flush()

        def interceptar(rota):
            nonlocal bloqueados
            req = rota.request
            muda = req.method in METODOS_QUE_MUDAM and eh_do_ahgora(req.url)
            url = req.url.lower()
            liberado = any(pal in url for pal in LIBERAR)
            leitura = any(pal in url for pal in LEITURAS_CONHECIDAS) and not modo["travado"]
            if muda and not liberado and not leitura:
                bloqueados += 1
                # valores SEMPRE disfarçados aqui: uma ficha inteira tem CPF, PIS etc.
                escrever({"BLOQUEADO": True, "metodo": req.method, "url": mascarar_url(req.url, mostrar_valores=False),
                          "headers_req": sorted(req.headers.keys()),
                          "corpo_req": estrutura_corpo_req(req.post_data, mostrar_valores=False)})
                print(f"   [bloqueado e gravado] {req.method} {mascarar_url(req.url)}")
                return rota.abort()
            return rota.continue_()

        def ao_responder(resposta):
            req = resposta.request
            if not eh_do_ahgora(resposta.url):
                return
            tipo = resposta.headers.get("content-type", "")
            if tipo.startswith("image/"):
                escrever({"metodo": req.method, "url": mascarar_url(req.url, mostrar_valores=True), "status": resposta.status,
                          "content_type": tipo, "obs": "imagem (não gravada)"})
            elif req.resource_type in TIPOS_INTERESSANTES:
                escrever(resumir_resposta(resposta))

        contexto.route("**/*", interceptar)
        contexto.on("response", ao_responder)
        pagina.goto(config.URL_BASE)
        print("\n>> MODO SEGURO ligado.")
        if LIBERAR:
            print(f">> Liberado (só leitura!): endereços com {LIBERAR}")
        print(">> Modo NAVEGAR: abra o funcionário e clique em ver a face normalmente.")
        print(">> ANTES de clicar em resetar: digite  t  e aperte ENTER aqui (modo TRAVADO).")
        print(">> Para terminar: aperte ENTER com a linha vazia.\n")
        while True:
            if select.select([sys.stdin], [], [], 0)[0]:
                linha = sys.stdin.readline().strip().lower()
                if linha == "t":
                    modo["travado"] = True
                    escrever({"marco": "TRAVADO a partir daqui"})
                    print(">> TRAVADO: nenhuma alteração passa. Pode clicar em resetar face e resetar senha.")
                    continue
                break
            try:
                pagina.wait_for_timeout(300)
            except Exception:
                break
        try:
            navegador.close()
        except Exception:
            pass

    print(f"OK: {bloqueados} ação(ões) bloqueada(s). Log em {arq_log.relative_to(config.RAIZ)}")
    print("Me mande esse arquivo. Ele não tem foto nem senha.")


if __name__ == "__main__":
    main()
