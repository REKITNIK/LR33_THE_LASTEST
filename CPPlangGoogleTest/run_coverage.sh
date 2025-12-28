#!/bin/bash
echo "📊 Generating REAL code coverage report..."
echo "==========================================="

# Проверяем, включено ли покрытие
if [ ! -f CMakeCache.txt ] || ! grep -q "ENABLE_COVERAGE:BOOL=ON" CMakeCache.txt 2>/dev/null; then
    echo "❌ Code coverage not enabled!"
    echo "   Rebuild with: cmake -DENABLE_COVERAGE=ON .."
    exit 1
fi

# Запускаем тесты
echo "🧪 Running tests..."
./tests_gtest --gtest_output=xml:test_results.xml
TEST_EXIT_CODE=$?

if [ $TEST_EXIT_CODE -ne 0 ]; then
    echo "⚠️  Some tests failed, but continuing with coverage..."
fi

echo "📊 Collecting coverage data..."

# Создаем директорию
mkdir -p coverage

# Используем gcovr для сбора данных
echo "🔧 Using gcovr..."
gcovr --root ${CMAKE_SOURCE_DIR} \
      --exclude-unreachable-branches \
      --print-summary \
      --html coverage/index.html \
      --html-title "REAL Code Coverage Report" \
      --sort-percentage

# Генерируем консольный отчет
echo ""
echo "📈 COVERAGE SUMMARY:"
echo "===================="
gcovr --root ${CMAKE_SOURCE_DIR} \
      --print-summary \
      --sort-percentage

# Создаем детализированный HTML отчет
echo "🔍 Generating detailed HTML report..."
gcovr --root ${CMAKE_SOURCE_DIR} \
      --html-details coverage/details.html \
      --html-title "Detailed Coverage"

# Копируем заголовочные файлы для удобства просмотра
echo "📁 Copying header files..."
for file in ${CMAKE_SOURCE_DIR}/*.h; do
    if [ -f "$file" ]; then
        filename=$(basename "$file")
        cp "$file" "coverage/$filename"
    fi
done

echo ""
echo "✅ REAL coverage report generated!"
echo "📊 Open: file://$(pwd)/coverage/index.html"
echo "🔍 Details: file://$(pwd)/coverage/details.html"

# Пытаемся открыть отчет
if command -v xdg-open &> /dev/null; then
    xdg-open coverage/index.html 2>/dev/null &
fi
