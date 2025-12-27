@echo off
echo Запуск Social Post Generator...
echo.

cd /d "%~dp0"

echo Активация виртуального окружения...
call venv\Scripts\activate.bat

echo Запуск веб-сервера...
echo.
echo Откройте в браузере: http://127.0.0.1:8000
echo Для остановки нажмите Ctrl+C
echo.

python backend.py

pause