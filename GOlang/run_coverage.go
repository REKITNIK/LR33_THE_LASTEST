
package main

import (
	"fmt"
	"os"
	"os/exec"
)

func main() {
	fmt.Println("=== Запуск тестов с измерением покрытия ===")
	
	// 1. Запускаем тесты с созданием coverage профиля
	fmt.Println("1. Запуск всех тестов...")
	cmd := exec.Command("go", "test", "-v", "-coverprofile=coverage.out", "./...")
	cmd.Stdout = os.Stdout
	cmd.Stderr = os.Stderr
	if err := cmd.Run(); err != nil {
		fmt.Printf("Ошибка запуска тестов: %v\n", err)
		os.Exit(1)
	}
	
	// 2. Анализируем покрытие
	fmt.Println("\n2. Анализ покрытия...")
	cmd = exec.Command("go", "tool", "cover", "-func=coverage.out")
	cmd.Stdout = os.Stdout
	cmd.Stderr = os.Stderr
	if err := cmd.Run(); err != nil {
		fmt.Printf("Ошибка анализа покрытия: %v\n", err)
		os.Exit(1)
	}
	
	// 3. Создаем HTML отчет
	fmt.Println("\n3. Создание HTML отчета...")
	cmd = exec.Command("go", "tool", "cover", "-html=coverage.out", "-o=coverage.html")
	if err := cmd.Run(); err != nil {
		fmt.Printf("Ошибка создания HTML отчета: %v\n", err)
		os.Exit(1)
	}
	
	fmt.Println("\n=== Отчеты созданы ===")
	fmt.Println("Текстовый отчет: coverage.out")
	fmt.Println("HTML отчет: coverage.html")
	fmt.Println("\nДля просмотра HTML отчета:")
	fmt.Println("  Linux/Mac: open coverage.html")
	fmt.Println("  Windows: start coverage.html")
}

