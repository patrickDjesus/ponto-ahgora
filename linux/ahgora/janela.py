"""Abre a ferramenta numa JANELA PRÓPRIA (sem abas nem barra de endereço).

Usa o "modo aplicativo" (--app) do Chrome/Chromium/Edge/Brave que estiver
instalado. Se não achar nenhum, usa o Chromium que o Playwright baixou.
Se nem isso der, abre no navegador padrão (aba normal).

O perfil da janela fica separado (sessao/janela), então ela abre como um
programa independente, e dá pra saber quando você fechou a janela.
"""
import logging
import os
import shutil
import subprocess
import webbrowser

from . import config

NAVEGADORES = [
    "google-chrome", "google-chrome-stable", "chromium", "chromium-browser",
    "microsoft-edge", "microsoft-edge-stable", "brave-browser",
]
PERFIL = config.RAIZ / "sessao" / "janela"
CLASSE = "PontoAhgora"  # usado pelo ícone na barra de tarefas


def _executavel():
    # 1º o Chromium que o Playwright baixou: sempre aceita o modo janela.
    #    (Chrome/Chromium instalados como Snap ou Flatpak às vezes ignoram e abrem como aba.)
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            caminho = p.chromium.executable_path
        if caminho and os.path.exists(caminho):
            return caminho
    except Exception:
        pass
    # 2º algum navegador do sistema, fora de /snap
    for nome in NAVEGADORES:
        caminho = shutil.which(nome)
        if caminho and "/snap/" not in os.path.realpath(caminho):
            return caminho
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
         f"--class={CLASSE}", f"--name={CLASSE}"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True,
    )


if __name__ == "__main__":
    abrir()
