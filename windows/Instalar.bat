@echo off
setlocal
rem INSTALA (ou ATUALIZA) o Ponto Ahgora neste PC. Dois cliques e pronto.
rem Copia para C:\Users\<voce>\PontoAhgora, cria o atalho e abre.
rem Login, mensagens e logs de uma instalacao anterior sao mantidos.
cd /d "%~dp0"
title Instalando o Ponto Ahgora
set "DEST=%USERPROFILE%\PontoAhgora"

if not exist "PontoAhgora.exe" (
  echo Este Instalar.bat tem que ficar junto do PontoAhgora.exe.
  echo Extraia o zip inteiro primeiro ^(botao direito ^> Extrair tudo^) e rode de novo.
  pause & exit /b 1
)

echo [1/3] Fechando a versao aberta (se tiver)...
taskkill /im PontoAhgora.exe /f >nul 2>nul
timeout /t 1 /nobreak >nul

echo [2/3] Copiando para %DEST% ...
if exist "%DEST%\_internal" rmdir /s /q "%DEST%\_internal"
robocopy "%~dp0." "%DEST%" /E /XD sessao personalizado logs prints /XF Instalar.bat /NFL /NDL /NJH /NJS /NP >nul
if errorlevel 8 (
  echo Falhou ao copiar. Feche o Ponto Ahgora, reinicie o PC e rode de novo.
  pause & exit /b 1
)

echo [3/3] Criando atalhos (Area de Trabalho e menu Iniciar)...
powershell -NoProfile -ExecutionPolicy Bypass -Command ^
  "$w = New-Object -ComObject WScript.Shell;" ^
  "foreach ($pasta in @([Environment]::GetFolderPath('Desktop'), [Environment]::GetFolderPath('Programs'))) {" ^
  "  $a = $w.CreateShortcut((Join-Path $pasta 'Ponto Ahgora.lnk'));" ^
  "  $a.TargetPath = '%DEST%\PontoAhgora.exe'; $a.WorkingDirectory = '%DEST%';" ^
  "  $a.IconLocation = '%DEST%\PontoAhgora.exe,0'; $a.Save() }"

echo.
echo Pronto! Use o atalho "Ponto Ahgora" na Area de Trabalho.
echo Ja pode apagar a pasta que voce baixou.
start "" "%DEST%\PontoAhgora.exe"
timeout /t 5 >nul
