#!/bin/bash
echo "🔧 Running tests with safe coverage collection..."

# Очищаем старые данные профилирования
echo "Cleaning old profiling data..."
find . -name "*.gcda" -delete 2>/dev/null || true
find . -name "*.gcno" -delete 2>/dev/null || true

# Устанавливаем переменные окружения для атомарного доступа
export GCOV_PREFIX=$(pwd)
export GCOV_PREFIX_STRIP=0

# Запускаем тесты ОДИН раз
echo "Running tests..."
./tests_gtest --gtest_output=xml:test_results.xml

# Проверяем наличие файлов покрытия
echo "Checking coverage files..."
if ls *.gcda 1> /dev/null 2>&1; then
    echo "✅ Coverage files generated successfully"
    
    # Анализируем покрытие
    echo "Analyzing coverage..."
    gcovr --root .. \
        --exclude-unreachable-branches \
        --print-summary \
        --html coverage.html \
        --html-title "Safe Coverage Report" \
        --sort-percentage
    
    echo ""
    echo "📊 COVERAGE REPORT:"
    gcovr --root .. --print-summary
else
    echo "❌ No coverage files generated!"
    echo "Check if --coverage flag is enabled during compilation"
fi
