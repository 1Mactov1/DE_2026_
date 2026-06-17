@echo off
chcp 65001 > nul
setlocal enabledelayedexpansion

echo ===== Проверка виртуального окружения =====
if not exist venv (
    echo Виртуальное окружение не найдено. Создаём...
    python -m venv venv
)

echo ===== Активация виртуального окружения =====
call venv\Scripts\activate.bat

echo ===== Установка зависимостей =====
pip install -r requirements.txt

echo ===== Создание/миграция БД и импорт данных выполняется автоматически при запуске app.py =====

echo ===== Запуск сервера =====
start http://127.0.0.1:5000
python app.py

echo ===== Создание дампа базы данных =====
python create_db_dump.py

pause