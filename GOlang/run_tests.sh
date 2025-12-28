#!/bin/bash

echo "=== Запуск тестов структур данных Go ==="
echo

# Удаляем старые отчеты
rm -f coverage.out coverage.html

# Сначала компилируем тесты
echo "1. Компиляция тестов..."
go build ./...

echo
echo "2. Запуск всех тестов..."
go test -v -coverprofile=coverage.out ./...

echo
echo "3. Анализ покрытия..."
go tool cover -func=coverage.out

echo
echo "4. Создание HTML отчета..."
go tool cover -html=coverage.out -o coverage.html

echo
echo "=== Отчеты созданы ==="
echo "Текстовый отчет: coverage.out"
echo "HTML отчет: coverage.html"
echo
echo "Для просмотра HTML отчета откройте файл coverage.html в браузере"

