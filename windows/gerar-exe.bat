@echo off
setlocal
rem Gera o PontoAhgora.exe. Rode UMA vez, so no PC que vai montar o programa.
rem Os outros PCs NAO precisam de Python: mande para eles o dist\PontoAhgora-equipe.zip.
cd /d "%~dp0"
title Gerando o PontoAhgora.exe

rem ---- 1. acha (ou instala sozinho) o Python 3.12 ----
set "PY="
set "PY312=%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
py -3.12 -c "" >nul 2>nul && set "PY=py -3.12"
if not defined PY if exist "%PY312%" set "PY="%PY312%""
if defined PY goto achou

echo Python 3.12 nao encontrado. Baixando do site oficial (python.org)...
set "INST=%TEMP%\python-3.12.10-amd64.exe"
curl -L --fail -o "%INST%" https://www.python.org/ftp/python/3.12.10/python-3.12.10-amd64.exe
if errorlevel 1 (
  echo.
  echo Nao consegui baixar o Python. Confira a internet ^(ou o proxy da rede^) e rode de novo.
  pause & exit /b 1
)
echo Instalando o Python 3.12 so para este usuario (sem pedir administrador)...
"%INST%" /quiet InstallAllUsers=0 PrependPath=0 Include_launcher=0 Include_test=0 Shortcuts=0
del "%INST%" >nul 2>nul
if not exist "%PY312%" (echo A instalacao do Python falhou. & pause & exit /b 1)
set "PY="%PY312%""

:achou
echo Usando o Python 3.12: %PY%

rem ---- 2. ambiente separado + bibliotecas ----
echo [1/3] Criando ambiente...
rem O ambiente fica fora da pasta do codigo (Downloads/antivirus nao atrapalham).
rem Se uma montagem antiga ficou presa, usa uma pasta nova em vez de travar.
set "VENV=%LOCALAPPDATA%\PontoAhgora-montagem\venv"
if exist "%VENV%" rmdir /s /q "%VENV%" >nul 2>nul
if exist "%VENV%" set "VENV=%LOCALAPPDATA%\PontoAhgora-montagem\venv-%RANDOM%%RANDOM%"
%PY% -m venv "%VENV%" || (echo Falhou ao criar o ambiente. Reinicie o PC e rode de novo. & pause & exit /b 1)
echo [2/3] Baixando bibliotecas (alguns minutos)...
"%VENV%\Scripts\python" -m pip install --disable-pip-version-check -r requirements.txt pyinstaller || (echo Falhou ao baixar as bibliotecas. Tem internet? & pause & exit /b 1)

rem ---- 3. monta o programa ----
echo [3/3] Montando o PontoAhgora.exe...
"%VENV%\Scripts\pyinstaller" --noconfirm PontoAhgora.spec || (echo Falhou ao gerar o .exe. & pause & exit /b 1)
copy /y LEIA-ME.txt dist\PontoAhgora\ >nul
copy /y Instalar.bat dist\PontoAhgora\ >nul
echo Montando o zip para a equipe...
if exist dist\PontoAhgora-equipe.zip del dist\PontoAhgora-equipe.zip
rem copia SEM sessao/personalizado/logs: o seu login nunca vai junto pro zip
set "ZIPTMP=%TEMP%\PontoAhgora-zip"
if exist "%ZIPTMP%" rmdir /s /q "%ZIPTMP%"
robocopy dist\PontoAhgora "%ZIPTMP%\PontoAhgora" /E /XD sessao personalizado logs prints /NFL /NDL /NJH /NJS /NP >nul
powershell -NoProfile -Command "Compress-Archive -Path '%ZIPTMP%\PontoAhgora' -DestinationPath 'dist\PontoAhgora-equipe.zip'" || (echo Falhou ao montar o zip. & pause & exit /b 1)
rmdir /s /q "%ZIPTMP%"
echo.
echo ============================================================
echo  Pronto!
echo  Mande para a equipe:  dist\PontoAhgora-equipe.zip
echo  Cada pessoa: extrai o zip e da dois cliques em Instalar.bat
echo  (no SEU PC tambem: rode o Instalar.bat de dentro do zip)
echo ============================================================
explorer dist
pause
