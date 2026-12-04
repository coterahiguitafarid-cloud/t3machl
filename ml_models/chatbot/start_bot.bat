@echo off
REM Lanzador del bot de motos de Telegram.
REM Doble clic para activarlo. Mantén esta ventana abierta mientras uses el bot.

cd /d "%~dp0"

set "PY=..\..\.venv\Scripts\python.exe"
if not exist "%PY%" set "PY=python"

if not exist ".env" (
    echo [ERROR] No existe el archivo .env en esta carpeta.
    echo Crea ml_models\chatbot\.env con la linea:
    echo     TELEGRAM_TOKEN=tu_token_de_BotFather
    echo.
    pause
    exit /b 1
)

echo ==================================================
echo   Iniciando bot de motos de Telegram...
echo   Deja esta ventana abierta. Para detenerlo: Ctrl+C
echo ==================================================
echo.

"%PY%" bot.py

echo.
echo El bot se detuvo. Revisa los mensajes de arriba.
pause
