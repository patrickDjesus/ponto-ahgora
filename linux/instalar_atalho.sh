#!/usr/bin/env bash
# Cria o ícone "Ponto Ahgora" no menu de aplicativos e na Área de Trabalho.
# Rode UMA vez:  ./instalar_atalho.sh
set -e
PASTA="$(cd "$(dirname "$(readlink -f "$0")")" && pwd)"
chmod +x "$PASTA/iniciar.sh"

CONTEUDO="[Desktop Entry]
Type=Application
Name=Ponto Ahgora
Comment=Buscar servidor e gerar a mensagem do ponto
Exec=\"$PASTA/iniciar.sh\"
Icon=x-office-calendar
Terminal=false
Categories=Office;
StartupWMClass=PontoAhgora"

# 1) Menu de aplicativos
mkdir -p "$HOME/.local/share/applications"
MENU="$HOME/.local/share/applications/ponto-ahgora.desktop"
printf '%s\n' "$CONTEUDO" > "$MENU"
chmod +x "$MENU"

# 2) Área de Trabalho (o nome da pasta muda com o idioma, por isso o xdg-user-dir)
DESKTOP_DIR="$(xdg-user-dir DESKTOP 2>/dev/null || echo "$HOME/Desktop")"
if [ -d "$DESKTOP_DIR" ]; then
  ATALHO="$DESKTOP_DIR/ponto-ahgora.desktop"
  printf '%s\n' "$CONTEUDO" > "$ATALHO"
  chmod +x "$ATALHO"
  # marca como "confiável" para abrir com duplo clique sem perguntar
  gio set "$ATALHO" metadata::trusted true 2>/dev/null || true
fi

echo "✅ Pronto! Procure 'Ponto Ahgora' no menu de aplicativos (ou na Área de Trabalho)."
