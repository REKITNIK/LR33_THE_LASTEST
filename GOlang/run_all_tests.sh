
#!/bin/bash

echo "=== Запуск ВСЕХ тестов структур данных Go ==="
echo

# Удаляем старые отчеты
rm -f coverage.out coverage.html

echo "1. Запуск основных тестов..."
go test -v -coverprofile=coverage.out ./...

echo
echo "2. Запуск расширенных тестов..."
go test -v -coverprofile=coverage2.out ./... 2>&1 | grep -E "(PASS|FAIL|Error|panic)"

echo
echo "3. Запуск тестов сериализации..."
go test -v -run ".*[Ss]erial.*" ./... 2>&1 | grep -E "(PASS|FAIL|RUN|Error)"

echo
echo "4. Объединение отчетов покрытия..."
# Если есть несколько файлов coverage, объединяем их
if [ -f coverage2.out ]; then
    echo "gocovmerge coverage.out coverage2.out > coverage_combined.out"
    # Для объединения нужен gocovmerge: go install github.com/wadey/gocovmerge@latest
    # Пока просто используем основной
fi

echo
echo "5. Анализ покрытия..."
go tool cover -func=coverage.out

echo
echo "6. Создание HTML отчета..."
go tool cover -html=coverage.out -o coverage.html

echo
echo "=== Отчеты созданы ==="
echo "Текстовый отчет: coverage.out"
echo "HTML отчет: coverage.html"
echo
echo "Для просмотра HTML отчета:"
echo "  open coverage.html  # Mac"
echo "  xdg-open coverage.html  # Linux"
echo "  start coverage.html  # Windows"

