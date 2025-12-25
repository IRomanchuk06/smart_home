#!/bin/bash
echo "🔧 Быстрая установка через APT"
echo "=============================="

# Install Flask via apt
echo "📦 Установка Flask через системный пакетный менеджер..."
sudo apt update
sudo apt install -y python3-flask

echo ""
echo "✅ Установка завершена!"
echo ""
echo "Для запуска выполните:"
echo "  python3 app.py"
echo ""
echo "Или создайте ярлык:"
echo "  chmod +x app.py"
echo "  ./app.py"
