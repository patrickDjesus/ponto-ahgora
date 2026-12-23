"""Abre a ferramenta numa JANELA PRÓPRIA (sem abas nem barra de endereço).

Versão Windows: usa o "modo aplicativo" (--app) do Microsoft Edge, que já vem
no Windows 10/11 (ou do Chrome, se não tiver Edge). Se não achar nenhum, abre
no navegador padrão (aba normal).

O perfil da janela fica separado (sessao/janela), então ela abre como um
programa independente, e dá pra saber quando você fechou a janela.
"""
import logging
import os
import shutil
import subprocess
import webbrowser

from . import config

PERFIL = config.RAIZ / "sessao" / "janela"
CLASSE = "PontoAhgora"


def _executavel():
    """Edge (vem em todo Windows 10/11); se não tiver, Chrome."""
    bases = [os.environ.get(v, "") for v in ("PROGRAMFILES(X86)", "PROGRAMFILES", "LOCALAPPDATA")]
    candidatos = []
    for b in filter(None, bases):
        candidatos += [os.path.join(b, "Microsoft", "Edge", "Application", "msedge.exe"),
                       os.path.join(b, "Google", "Chrome", "Application", "chrome.exe")]
    for c in candidatos:
        if os.path.exists(c):
            return c
    for nome in ("msedge", "chrome"):
        c = shutil.which(nome)
        if c:
            return c
    return None


def abrir(url=None):
    """Abre a janela. Devolve o processo (Popen) ou None se caiu no navegador padrão."""
    url = url or f"http://127.0.0.1:{config.PORTA}"
    exe = _executavel()
    if not exe:
        webbrowser.open(url)
        return None
    PERFIL.mkdir(parents=True, exist_ok=True, mode=0o700)
    logging.getLogger("ponto").info("janela: abrindo com %s", os.path.basename(exe))
    return subprocess.Popen(
        [exe, f"--app={url}", f"--user-data-dir={PERFIL}", "--window-size=1040,880",
         "--no-first-run", "--no-default-browser-check",
         # esconde a faixa "Chrome for Testing… apenas para testes automatizados"
         "--test-type", "--disable-infobars",
         "--disable-features=msEdgeSidebarV2,msHubApps"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )


if __name__ == "__main__":
    abrir()
