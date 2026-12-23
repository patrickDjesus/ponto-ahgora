"""Atualização pela internet, a partir das versões publicadas no GitHub (aba "Releases").

- Procura: pergunta ao GitHub qual é a última versão publicada (só leitura, sem login).
- Atualiza (só quando a pessoa clica e confirma): baixa o pacote da versão nova, troca os
  arquivos da ferramenta e reabre. NUNCA mexe em: login do Ahgora (sessao/), mensagens
  (personalizado/), .env, logs/ e prints/.

Linux: o pacote é "ponto-ahgora-linux.zip" (código); se o requirements.txt mudou, instala
as bibliotecas novas. Windows (.exe): o pacote é "PontoAhgora-equipe.zip"; como o .exe não
pode se substituir enquanto está aberto, um script pequeno espera ele fechar, copia e reabre.
"""
import json
import logging
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import zipfile
from pathlib import Path

import requests

from . import config
from .versao import VERSAO

log = logging.getLogger("ponto")

API = os.getenv("ATUALIZACAO_API", "https://api.github.com").rstrip("/")
NO_EXE = getattr(sys, "frozen", False)
ARQUIVO_DO_PACOTE = "PontoAhgora-equipe.zip" if NO_EXE else "ponto-ahgora-linux.zip"
NUNCA_MEXER = {"sessao", "personalizado", "logs", "prints", ".env", ".venv"}
TAMANHO_MAX = 400_000_000
_trava = threading.Lock()


class ErroAtualizacao(Exception):
    pass


def repositorio():
    """'dono/nome' do repositório no GitHub (config.toml > [atualizacao] repositorio)."""
    try:
        import tomllib
    except ModuleNotFoundError:  # Python 3.10
        import tomli as tomllib
    try:
        with open(config.ARQ_MENSAGENS, "rb") as f:
            repo = str(tomllib.load(f).get("atualizacao", {}).get("repositorio", "")).strip()
    except OSError:
        repo = ""
    repo = os.getenv("ATUALIZACAO_REPO", repo).strip()
    return repo if re.fullmatch(r"[A-Za-z0-9-]+/[A-Za-z0-9_.-]+", repo) else ""


def _numeros(versao):
    achados = re.findall(r"\d+", str(versao))
    return tuple(int(x) for x in achados[:3]) + (0,) * (3 - min(3, len(achados)))


def _cabecalhos(accept="application/vnd.github+json"):
    """Repositório privado: precisa de uma chave SÓ DE LEITURA no .env (ATUALIZACAO_TOKEN).
    A chave nunca vai para o código nem para o log."""
    h = {"Accept": accept, "User-Agent": "PontoAhgora-atualizador"}
    token = os.getenv("ATUALIZACAO_TOKEN", "").strip()
    if token:
        h["Authorization"] = f"Bearer {token}"
    return h


def _github(caminho):
    r = requests.get(f"{API}{caminho}", timeout=10, headers=_cabecalhos())
    if r.status_code == 401:
        raise ErroAtualizacao("A chave do GitHub (ATUALIZACAO_TOKEN no .env) não vale mais. Peça uma nova ao TI.")
    if r.status_code == 404 and caminho.endswith("/releases/latest"):
        # o GitHub diz "não encontrado" tanto para "sem versão publicada" quanto para "não existe/privado"
        repo = requests.get(f"{API}{caminho.rsplit('/releases', 1)[0]}", timeout=10, headers=_cabecalhos())
        if repo.status_code == 200:
            raise ErroAtualizacao("Repositório achado, mas ainda não tem nenhuma versão publicada "
                                  "(no GitHub: aba Actions > Publicar versão > Run workflow).")
        raise ErroAtualizacao("Não achei o repositório no GitHub. Se ele for privado, falta a chave "
                              "ATUALIZACAO_TOKEN no .env (veja o README).")
    if r.status_code == 404:
        raise ErroAtualizacao("O GitHub não achou o que foi pedido.")
    if r.status_code == 403:
        raise ErroAtualizacao("O GitHub pediu para esperar um pouco (muitas consultas). Tente daqui a uma hora.")
    if r.status_code != 200:
        raise ErroAtualizacao(f"O GitHub respondeu com erro ({r.status_code}).")
    return r.json()


def checar():
    """Compara a versão instalada com a última publicada. Só leitura."""
    repo = repositorio()
    base = {"atual": VERSAO, "repositorio": repo, "no_exe": NO_EXE}
    if not repo:
        return {**base, "configurado": False, "disponivel": False}
    try:
        rel = _github(f"/repos/{repo}/releases/latest")
    except requests.RequestException:
        raise ErroAtualizacao("Sem conexão com o GitHub agora. Confira a internet.")
    nova = str(rel.get("tag_name") or "").lstrip("vV")
    pacote = next((a for a in rel.get("assets") or [] if a.get("name") == ARQUIVO_DO_PACOTE), None)
    disponivel = bool(nova) and _numeros(nova) > _numeros(VERSAO) and pacote is not None
    return {**base, "configurado": True, "disponivel": disponivel, "nova": nova,
            "notas": str(rel.get("body") or "").strip()[:3000],
            "publicada": str(rel.get("published_at") or "")[:10],
            "pacote_pronto": pacote is not None}


# ------------------------------------------------------------------ aplicar
def _baixar(url, destino):
    # pelo endereço da API do arquivo: funciona também em repositório privado (com a chave)
    with requests.get(url, timeout=60, stream=True, headers=_cabecalhos("application/octet-stream")) as r:
        if r.status_code != 200:
            raise ErroAtualizacao(f"Não consegui baixar a versão nova ({r.status_code}).")
        total = 0
        with open(destino, "wb") as f:
            for pedaco in r.iter_content(1 << 16):
                total += len(pedaco)
                if total > TAMANHO_MAX:
                    raise ErroAtualizacao("O pacote da versão nova veio grande demais.")
                f.write(pedaco)


def _extrair(zip_path, pasta):
    """Extrai com segurança (nada sai da pasta) e devolve a pasta com os arquivos."""
    pasta = Path(pasta).resolve()
    with zipfile.ZipFile(zip_path) as z:
        for nome in z.namelist():
            alvo = (pasta / nome).resolve()
            if not str(alvo).startswith(str(pasta) + os.sep) and alvo != pasta:
                raise ErroAtualizacao("Pacote da versão nova com caminho estranho. Nada foi trocado.")
        z.extractall(pasta)
    itens = [p for p in pasta.iterdir() if p.name != "__MACOSX"]
    return itens[0] if len(itens) == 1 and itens[0].is_dir() else pasta   # tira a pasta de cima, se tiver


def _copiar_por_cima(origem, destino):
    for item in origem.iterdir():
        if item.name in NUNCA_MEXER:
            continue
        alvo = destino / item.name
        if item.is_dir():
            shutil.copytree(item, alvo, dirs_exist_ok=True)
        else:
            shutil.copy2(item, alvo)


def aplicar():
    """Baixa e instala a versão nova. Devolve {nova}. Quem chama reinicia a ferramenta."""
    if not _trava.acquire(blocking=False):
        raise ErroAtualizacao("Já tem uma atualização em andamento.")
    try:
        info = checar()
        if not info.get("disponivel"):
            raise ErroAtualizacao("Não tem versão nova para instalar.")
        rel = _github(f"/repos/{info['repositorio']}/releases/latest")
        pacote = next(a for a in rel["assets"] if a.get("name") == ARQUIVO_DO_PACOTE)
        url = str(pacote.get("url") or pacote.get("browser_download_url") or "")
        if not url.startswith("https://") and not os.getenv("ATUALIZACAO_API"):
            raise ErroAtualizacao("Endereço do pacote estranho. Nada foi trocado.")
        tmp = Path(tempfile.mkdtemp(prefix="pontoahgora-atualizacao-"))
        zip_path = tmp / ARQUIVO_DO_PACOTE
        log.info("atualização: baixando a versão %s", info["nova"])
        _baixar(url, zip_path)
        novos = _extrair(zip_path, tmp / "novo")
        if NO_EXE:
            if not (novos / "PontoAhgora.exe").exists():
                raise ErroAtualizacao("O pacote da versão nova não tem o PontoAhgora.exe. Nada foi trocado.")
            _preparar_troca_windows(novos)
        else:
            if not (novos / "app.py").exists() or not (novos / "ahgora").is_dir():
                raise ErroAtualizacao("O pacote da versão nova está incompleto. Nada foi trocado.")
            req_antes = (config.RAIZ / "requirements.txt").read_bytes() if (config.RAIZ / "requirements.txt").exists() else b""
            _copiar_por_cima(novos, config.RAIZ)
            if (config.RAIZ / "requirements.txt").read_bytes() != req_antes:
                log.info("atualização: bibliotecas mudaram, instalando")
                subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--disable-pip-version-check",
                                "-r", str(config.RAIZ / "requirements.txt")], cwd=config.RAIZ, timeout=900, check=False)
            for script in ("iniciar.sh", "instalar.sh", "instalar_atalho.sh"):
                if (config.RAIZ / script).exists():
                    os.chmod(config.RAIZ / script, 0o755)
            shutil.rmtree(tmp, ignore_errors=True)
        log.info("atualização: versão %s instalada", info["nova"])
        return {"nova": info["nova"]}
    finally:
        _trava.release()


_script_windows = None


def _preparar_troca_windows(novos):
    """O .exe não pode se substituir aberto: um .bat espera ele fechar, copia e reabre (sem janela nova)."""
    global _script_windows
    bat = novos.parent / "trocar.bat"
    excluir = " ".join(sorted(NUNCA_MEXER))
    bat.write_text("\r\n".join([
        "@echo off",
        f"set PID={os.getpid()}",
        ":espera",
        'tasklist /fi "PID eq %PID%" | find "%PID%" >nul && (timeout /t 1 /nobreak >nul & goto espera)',
        f'if exist "{config.RAIZ}\\_internal" rmdir /s /q "{config.RAIZ}\\_internal"',
        f'robocopy "{novos}" "{config.RAIZ}" /E /XD {excluir} /XF Instalar.bat /NFL /NDL /NJH /NJS /NP >nul',
        f'start "" "{config.RAIZ}\\PontoAhgora.exe" --sem-janela',
        "",
    ]), encoding="utf-8")
    _script_windows = bat


def reiniciar():
    """Fecha esta ferramenta e liga a versão nova sem abrir outra janela (a página que já está
    aberta espera a ferramenta voltar e recarrega sozinha)."""
    def depois():
        time.sleep(1.2)               # dá tempo da resposta chegar na página
        if NO_EXE and _script_windows:
            subprocess.Popen(["cmd", "/c", str(_script_windows)], close_fds=True,
                             creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)
                             | getattr(subprocess, "DETACHED_PROCESS", 0))
        elif not NO_EXE:
            env = dict(os.environ, SEM_JANELA="1")
            config.PASTA_LOGS.mkdir(exist_ok=True)
            saida = open(config.PASTA_LOGS / "app.out", "a")
            subprocess.Popen(["sh", "-c", f"sleep 2; exec {json.dumps(sys.executable)} app.py"], cwd=config.RAIZ,
                             env=env, stdout=saida, stderr=saida, start_new_session=True)
        os._exit(0)
    threading.Thread(target=depois, daemon=True).start()
