
#!/bin/bash

echo "=== Тестирование с фокусом на покрытие ==="
echo

# Компилируем все
echo "Компиляция..."
go build ./...

# Запускаем тесты для каждого файла отдельно
echo
echo "Запуск тестов по категориям..."

echo "1. Array..."
go test -v -coverprofile=array.cov -run "TestArray" .

echo "2. ForwardList..."
go test -v -coverprofile=forward.cov -run "TestForward" .

echo "3. DoubleList..."
go test -v -coverprofile=double.cov -run "TestDouble" .

echo "4. Queue..."
go test -v -coverprofile=queue.cov -run "TestQueue" .

echo "5. Stack..."
go test -v -coverprofile=stack.cov -run "TestStack" .

echo "6. HashTable..."
go test -v -coverprofile=hash.cov -run "TestHash" .

echo "7. FullBinaryTree..."
go test -v -coverprofile=tree.cov -run "TestFull" .

echo "8. Сериализация..."
go test -v -coverprofile=serial.cov -run ".*[Ss]erial.*" .

echo
echo "Общее покрытие:"
go tool cover -func=coverage.out 2>/dev/null || echo "Запустите сначала ./run_tests.sh"

