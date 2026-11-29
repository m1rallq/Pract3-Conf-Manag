@echo off
rem Запуск ассемблера: run.bat -i ФАЙЛ.asm -o ФАЙЛ.bin [-t]
rem Запуск тестов:     run.bat test
cd /d "%~dp0"
if "%1"=="test" (
    python -m unittest discover -s tests -t . -v
) else (
    python src\main.py %*
)
