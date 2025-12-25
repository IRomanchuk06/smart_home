#!/bin/bash
echo "🏠 Запуск Smart Home System..."
echo ""

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "❌ Виртуальное окружение не найдено!"
    echo "Запустите сначала: ./install.sh"
    exit 1
fi

# Activate venv and run
source venv/bin/activate
python3 app.py
