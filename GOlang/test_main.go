
package main

import (
	"fmt"
	"os"
	"testing"
)

// Этот файл помогает go test найти все тесты

func TestMain(m *testing.M) {
	fmt.Println("=== Запуск тестов структур данных ===")
	result := m.Run()
	fmt.Println("=== Тесты завершены ===")
	os.Exit(result)
}

// Пустая функция для избежания ошибки компиляции
func TestDummy(t *testing.T) {
	// Этот тест никогда не запускается, нужен только для go test
}

