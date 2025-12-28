#!/bin/bash
# Простой скрипт для получения реального покрытия

cd "$(dirname "$0")"

echo "🚀 Getting REAL code coverage..."
echo "================================"

# Удаляем старую сборку
echo "1. Cleaning old build..."
rm -rf build
mkdir -p build
cd build

# Собираем с покрытием
echo "2. Building with coverage..."
cmake -DENABLE_COVERAGE=ON ..
make -j$(nproc)

# Запускаем покрытие
echo "3. Running coverage analysis..."
make coverage

echo ""
echo "🎉 Done! Real coverage data available in build/coverage/"
