"""Ponto de entrada do PontoAhgora.exe (Windows).

Dois cliques no .exe:
  - se a ferramenta já estiver aberta, só abre a janela de novo;
  - se não, liga a ferramenta e abre a janela.
O próprio .exe também é usado para o login: PontoAhgora.exe --entrar
"""
import multiprocessing
import sys
import urllib.request


def _sem_console_para_arquivo(config):
    # Sem janela preta de console, print() não teria para onde ir: manda para o log.
    if sys.stdout is None or sys.stderr is None:
        config.PASTA_LOGS.mkdir(exist_ok=True)
        arquivo = open(config.PASTA_LOGS / "app.out", "a", encoding="utf-8", buffering=1)
        sys.stdout = sys.stdout or arquivo
        sys.stderr = sys.stderr or arquivo


def main():
    multiprocessing.freeze_support()
    from ahgora import config
    _sem_console_para_arquivo(config)

    if "--sem-janela" in sys.argv:      # reaberto pela atualização: a janela que já estava aberta recarrega sozinha
        import os
        os.environ["SEM_JANELA"] = "1"
    if "--resetar" in sys.argv:          # reset de senha numa janela do navegador (chamado pela ferramenta)
        from ahgora import reset_senha
        sys.exit(reset_senha.main(sys.argv[sys.argv.index("--resetar") + 1:]))
    if "--entrar" in sys.argv:
        import entrar
        sys.exit(entrar.main())

    url = f"http://127.0.0.1:{config.PORTA}"
    try:
        urllib.request.urlopen(url + "/api/info", timeout=2)
        from ahgora import janela  # já está rodando: só abre a janela
        janela.abrir(url)
        return
    except Exception:
        pass

    import app
    app.iniciar()


if __name__ == "__main__":
    main()
