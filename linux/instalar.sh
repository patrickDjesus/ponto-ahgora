#!/usr/bin/env bash
# INSTALA (ou ATUALIZA) o Ponto Ahgora. Botão direito > "Executar como programa".
# Faz tudo sozinho: copia para ~/PontoAhgora, baixa o que precisa, cria o ícone e abre.
# Rodar de novo com uma versão nova = atualizar (login, mensagens e .env ficam).

ORIGEM="$(cd "$(dirname "$(readlink -f "$0")")" && pwd)"

# Aberto com duplo clique (sem terminal)? Reabre numa janela de terminal pra mostrar o progresso.
if [ ! -t 1 ] && [ -z "$PONTO_NO_TERMINAL" ] && [ -n "$DISPLAY$WAYLAND_DISPLAY" ]; then
  export PONTO_NO_TERMINAL=1
  for t in gnome-terminal x-terminal-emulator xfce4-terminal konsole mate-terminal; do
    command -v "$t" >/dev/null || continue
    if [ "$t" = gnome-terminal ]; then gnome-terminal -- bash "$ORIGEM/instalar.sh" 2>/dev/null && exit 0
    else "$t" -e bash "$ORIGEM/instalar.sh" 2>/dev/null && exit 0; fi
  done
  unset PONTO_NO_TERMINAL      # nenhum terminal abriu: instala assim mesmo, sem mostrar
fi

DEST="$HOME/PontoAhgora"
fim() {
  echo
  [ -n "$PONTO_NO_TERMINAL" ] && read -rp "Aperte ENTER para fechar." _
  exit "$1"
}
erro() { echo; echo "❌ $1"; fim 1; }

echo "=== Instalando o Ponto Ahgora em $DEST ==="

command -v python3 >/dev/null || erro "Python 3 não encontrado. (Zorin/Ubuntu já vêm com ele: chame o TI.)"

# 1) desliga a versão aberta (senão continua rodando a antiga)
for p in $(pgrep -f "app.py" 2>/dev/null); do
  [ "$(readlink "/proc/$p/cwd" 2>/dev/null)" = "$DEST" ] && kill "$p" 2>/dev/null
done

# 2) copia o código, sem mexer em login, mensagens, configurações e ambiente
echo "[1/4] Copiando arquivos..."
mkdir -p "$DEST" || erro "Não consegui criar a pasta $DEST."
if [ "$ORIGEM" != "$DEST" ]; then
  tar -C "$ORIGEM" --exclude=./.venv --exclude=./sessao --exclude=./personalizado \
      --exclude=./logs --exclude=./prints --exclude=./.env --exclude='*.zip' \
      --exclude='__pycache__' -cf - . | tar -C "$DEST" -xf - || erro "Falha ao copiar os arquivos."
fi
cd "$DEST" || erro "Pasta $DEST sumiu."
[ -f .env ] || cp .env.example .env
chmod 600 .env
chmod +x iniciar.sh instalar_atalho.sh instalar.sh 2>/dev/null

# 3) ambiente Python (só na 1ª vez; depois só confere)
echo "[2/4] Preparando o Python..."
if ! .venv/bin/python -m pip --version >/dev/null 2>&1; then
  rm -rf .venv
  if ! python3 -m venv .venv >/dev/null 2>&1; then
    rm -rf .venv
    echo "      Falta um pacote do sistema (python3-venv). Vai pedir a SUA senha do computador:"
    if command -v pkexec >/dev/null; then pkexec apt-get install -y python3-venv
    else sudo apt-get install -y python3-venv; fi
    python3 -m venv .venv || erro "Não consegui preparar o Python. Chame o TI."
  fi
fi

echo "[3/4] Baixando bibliotecas e o navegador (na 1ª vez demora uns minutos)..."
.venv/bin/python -m pip install -q --disable-pip-version-check -r requirements.txt \
  || erro "Falha ao baixar as bibliotecas. Tem internet? (Se a rede usa proxy, coloque no .env.)"
mkdir -p logs
if ! .venv/bin/python -m playwright install chromium > logs/instalar.log 2>&1; then
  # download bloqueado (proxy/firewall)? usa um Chrome/Chromium que já esteja no PC
  NAV=""
  for n in google-chrome google-chrome-stable chromium chromium-browser microsoft-edge; do
    c="$(command -v "$n")" && [[ "$(readlink -f "$c")" != /snap/* ]] && NAV="$c" && break
  done
  [ -n "$NAV" ] || erro "Não consegui baixar o navegador do login (veja logs/instalar.log). Tem internet?"
  grep -q '^CHROMIUM_PATH=' .env || echo "CHROMIUM_PATH=$NAV" >> .env
  echo "      (download bloqueado; vou usar o navegador do PC: $NAV)"
fi

# 4) ícone e abrir
echo "[4/4] Criando o ícone..."
./instalar_atalho.sh >/dev/null || echo "      (não consegui criar o ícone; abra pelo $DEST/iniciar.sh)"

echo
echo "✅ Pronto! Procure 'Ponto Ahgora' na Área de Trabalho ou no menu."
echo "   Já pode apagar a pasta que você baixou."
setsid ./iniciar.sh >/dev/null 2>&1 < /dev/null &
fim 0
