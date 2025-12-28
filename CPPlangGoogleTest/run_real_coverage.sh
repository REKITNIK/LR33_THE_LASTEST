#!/bin/bash
echo "🧪 Running tests with coverage..."
echo "======================================"

# Запускаем тесты
./tests_gtest --gtest_output=xml:test_results.xml
TEST_RESULT=$?

if [ $TEST_RESULT -ne 0 ]; then
    echo "⚠️  Some tests failed, but continuing with coverage..."
fi

echo "📊 Collecting coverage data..."

# Проверяем доступные инструменты
if command -v gcovr &> /dev/null; then
    echo "🔧 Using gcovr..."
    collect_coverage_gcovr
elif command -v lcov &> /dev/null; then
    echo "🔧 Using lcov..."
    collect_coverage_lcov
else
    echo "❌ No coverage tools found!"
    echo "Install: sudo apt-get install lcov gcovr"
    exit 1
fi

echo "✅ Real coverage report generated!"
echo "📁 Open 'coverage/index.html' in your browser"

collect_coverage_gcovr() {
    mkdir -p coverage
    gcovr --root ${CMAKE_SOURCE_DIR} \
          --exclude-unreachable-branches \
          --print-summary \
          --html-details coverage/index.html \
          --html-title "Real Code Coverage Report" \
          --html-medium-threshold 75 \
          --html-high-threshold 90
    
    # Генерируем консольный отчет
    gcovr --root ${CMAKE_SOURCE_DIR} \
          --print-summary \
          --sort-uncovered
    
    # Сохраняем JSON для анализа
    gcovr --root ${CMAKE_SOURCE_DIR} \
          --json coverage/coverage.json
}

collect_coverage_lcov() {
    mkdir -p coverage
    
    # Собираем данные
    lcov --capture --directory . --output-file coverage.info
    lcov --remove coverage.info '/usr/*' --output-file coverage.info
    
    # Генерируем отчет
    genhtml coverage.info --output-directory coverage \
        --title "Real Code Coverage Report" \
        --show-details \
        --legend
    
    # Показываем сводку
    lcov --summary coverage.info
}
