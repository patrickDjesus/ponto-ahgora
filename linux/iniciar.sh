#!/usr/bin/env bash
# Abre a ferramenta. Pode ser chamado pelo ícone (sem terminal).
# - Se ela já estiver ligada: só abre a página no navegador.
# - Se não: liga em segundo plano (ela mesma abre a página).
cd "$(dirname "$(readlink -f "$0")")" || exit 1
PY=".venv/bin/python"
URL="http://127.0.0.1:8000"

avisar() { command -v notify-send >/dev/null && notify-send "Ponto Ahgora" "$1"; }

if [ ! -x "$PY" ]; then
  avisar "Ambiente Python não encontrado (.venv). Veja o README."
  exit 1
fi

if "$PY" -c "import urllib.request; urllib.request.urlopen('$URL/api/info', timeout=2)" 2>/dev/null; then
  # já está ligada: só abre (ou traz) a janela
  "$PY" -m ahgora.janela >/dev/null 2>&1 &
  exit 0
fi

mkdir -p logs
nohup "$PY" app.py >> logs/app.out 2>&1 &
PID=$!
sleep 4
if ! kill -0 "$PID" 2>/dev/null; then
  avisar "A ferramenta não conseguiu ligar. Veja logs/app.out"
  exit 1
fi
