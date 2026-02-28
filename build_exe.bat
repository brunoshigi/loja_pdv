@echo off
REM ============================================================
REM  Lucas Acrilicos - Build do Executavel Windows
REM  Execute este script em uma maquina Windows com Python 3.10+
REM ============================================================

echo.
echo ====================================================
echo   Lucas Acrilicos - Gerando Executavel
echo ====================================================
echo.

REM Verificar Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERRO] Python nao encontrado! Instale Python 3.10+ de python.org
    echo        Certifique-se de marcar "Add Python to PATH" na instalacao.
    pause
    exit /b 1
)

REM Instalar dependencias
echo [1/4] Instalando dependencias...
pip install -r requirements.txt
if errorlevel 1 (
    echo [ERRO] Falha ao instalar dependencias.
    pause
    exit /b 1
)

REM Instalar PyInstaller
echo [2/4] Instalando PyInstaller...
pip install pyinstaller>=6.0.0
if errorlevel 1 (
    echo [ERRO] Falha ao instalar PyInstaller.
    pause
    exit /b 1
)

REM Gerar icone .ico a partir da logo
echo [3/4] Gerando icone...
python create_icon.py
if errorlevel 1 (
    echo [ERRO] Falha ao gerar icone.
    pause
    exit /b 1
)

REM Gerar executavel
echo [4/4] Gerando executavel...
pyinstaller --clean loja_pdv.spec
if errorlevel 1 (
    echo [ERRO] Falha ao gerar executavel.
    pause
    exit /b 1
)

echo.
echo ====================================================
echo   BUILD CONCLUIDO COM SUCESSO!
echo ====================================================
echo.
echo   O executavel esta em:
echo   dist\LucasAcrilicos_PDV.exe
echo.
echo   Copie o arquivo .exe para onde desejar.
echo   O banco de dados sera criado automaticamente
echo   na mesma pasta do executavel.
echo.
pause
