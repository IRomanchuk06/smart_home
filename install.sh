#!/bin/bash
echo "🔧 Установка Smart Home System"
echo "=============================="

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 не найден. Установка..."
    sudo apt update
    sudo apt install -y python3 python3-venv python3-pip
fi

echo "✅ Python установлен"

# Create virtual environment
echo "📦 Создание виртуального окружения..."
python3 -m venv venv

# Activate and install Flask
echo "📦 Установка Flask в venv..."
source venv/bin/activate
pip install flask

echo ""
echo "✅ Установка завершена!"
echo ""
echo "Для запуска выполните:"
echo "  ./run.sh"
