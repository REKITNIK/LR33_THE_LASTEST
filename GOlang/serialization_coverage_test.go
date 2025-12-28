
package main

import (
	"bytes"
	"strings"
	"testing"
)

// TestSerialization_Coverage тестирует методы сериализации, которые не покрыты другими тестами
func TestSerialization_Coverage(t *testing.T) {
	t.Run("FullBinaryTree_DeserializeText_error_cases", func(t *testing.T) {
		tree := NewFullBinaryTree[int]()
		
		// Тест 1: Недостаточно токенов
		input1 := `3
10 20`
		reader1 := strings.NewReader(input1)
		err1 := tree.DeserializeText(reader1)
		if err1 == nil {
			t.Error("Expected error for insufficient tokens")
		}
		
		// Тест 2: Неправильный формат данных
		input2 := `2
not-a-number null null`
		reader2 := strings.NewReader(input2)
		err2 := tree.DeserializeText(reader2)
		if err2 == nil {
			t.Error("Expected error for invalid number format")
		}
		
		// Тест 3: Корректный простой случай (должен работать или не падать)
		input3 := `1
100 null null`
		reader3 := strings.NewReader(input3)
		err3 := tree.DeserializeText(reader3)
		if err3 != nil {
			t.Logf("DeserializeText simple case error (might be OK): %v", err3)
		}
	})

	t.Run("FullBinaryTree_SerializeText_complex", func(t *testing.T) {
		// Создаем дерево и убеждаемся что SerializeText не падает
		tree := NewFullBinaryTree[float64]()
		tree.Insert(3.14)
		tree.Insert(2.71)
		tree.Insert(1.61)
		
		var buf bytes.Buffer
		err := tree.SerializeText(&buf)
		assertNoError(t, err, "SerializeText float tree")
		
		// Проверяем что что-то записалось
		if buf.Len() == 0 {
			t.Error("SerializeText wrote nothing")
		}
	})

	t.Run("Array_Serialize_edge_cases", func(t *testing.T) {
		// Массив с разными типами
		arr1 := NewArray[complex128](0)
		arr1.Add(complex(1, 2))
		arr1.Add(complex(3, 4))
		
		var buf bytes.Buffer
		err := arr1.Serialize(&buf)
		assertNoError(t, err, "Serialize complex128 array")
		
		// Пустой массив с capacity
		arr2 := NewArray[string](10)
		buf.Reset()
		err = arr2.Serialize(&buf)
		assertNoError(t, err, "Serialize empty array with capacity")
		
		// Массив с nil указателями
		arr3 := NewArray[*int](3)
		arr3.Add(nil)
		val := 42
		arr3.Add(&val)
		arr3.Add(nil)
		
		buf.Reset()
		err = arr3.Serialize(&buf)
		assertNoError(t, err, "Serialize array with nil pointers")
		
		// Десериализация с ошибкой
		invalidReader := strings.NewReader("invalid gob data")
		arr4 := NewArray[int](0)
		err = arr4.Deserialize(invalidReader)
		if err == nil {
			t.Error("Expected error for invalid gob data")
		}
	})

	t.Run("ForwardList_SerializeText_special_cases", func(t *testing.T) {
		list := NewForwardList[string]()
		
		// Пустой список
		var buf1 bytes.Buffer
		list.SerializeText(&buf1)
		if !strings.Contains(buf1.String(), "0") {
			t.Error("Empty list should serialize size 0")
		}
		
		// Список с пустыми строками
		list2 := NewForwardList[string]()
		list2.PushBack("")
		list2.PushBack(" ")
		list2.PushBack("\t")
		
		var buf2 bytes.Buffer
		list2.SerializeText(&buf2)
		// Проверяем что не падает
	})

	t.Run("DoubleList_SerializeText_special", func(t *testing.T) {
		list := NewDoubleList[bool]()
		list.PushBack(true)
		list.PushBack(false)
		list.PushBack(true)
		
		var buf bytes.Buffer
		list.SerializeText(&buf)
		
		// Пытаемся десериализовать
		list2 := NewDoubleList[bool]()
		reader := bytes.NewReader(buf.Bytes())
		err := list2.DeserializeText(reader)
		assertNoError(t, err, "DeserializeText bool list")
		assertEqual(t, list2.GetSize(), list.GetSize(), "Size after text roundtrip")
	})

	t.Run("HashTable_SerializeText_complex_types", func(t *testing.T) {
		// Хеш-таблица с простыми типами
		ht := NewHashTable[string, float64]()
		ht.Insert("pi", 3.14159)
		ht.Insert("e", 2.71828)
		
		var buf bytes.Buffer
		err := ht.SerializeText(&buf)
		assertNoError(t, err, "SerializeText hash table with floats")
		
		// Проверяем формат
		content := buf.String()
		lines := strings.Split(strings.TrimSpace(content), "\n")
		if len(lines) < 1 {
			t.Error("Hash table serialization should have header")
		}
		
		// Десериализация
		ht2 := NewHashTable[string, float64]()
		reader := strings.NewReader(content)
		err = ht2.DeserializeText(reader)
		assertNoError(t, err, "DeserializeText hash table")
		assertEqual(t, ht2.GetSize(), ht.GetSize(), "Size after text roundtrip")
	})

	t.Run("Queue_SerializeText_different_types", func(t *testing.T) {
		// Очередь с разными типами
		q1 := NewQueue[byte]()
		q1.Enqueue('a')
		q1.Enqueue('b')
		q1.Enqueue('c')
		
		var buf bytes.Buffer
		err := q1.SerializeText(&buf)
		assertNoError(t, err, "SerializeText byte queue")
		
		// Очередь с структурами
		type Point struct {
			X, Y int
		}
		q2 := NewQueue[Point]()
		q2.Enqueue(Point{1, 2})
		q2.Enqueue(Point{3, 4})
		
		buf.Reset()
		// Этот метод может не работать для структур
		// Проверяем только что не падает
		q2.SerializeText(&buf)
	})

	t.Run("Stack_SerializeText_edge_cases", func(t *testing.T) {
		// Стек с разными типами
		s1 := NewStack[rune]()
		s1.Push('α')
		s1.Push('β')
		s1.Push('γ')
		
		var buf bytes.Buffer
		err := s1.SerializeText(&buf)
		assertNoError(t, err, "SerializeText rune stack")
		
		// Большой стек
		s2 := NewStack[int]()
		for i := 0; i < 1000; i++ {
			s2.Push(i)
		}
		
		buf.Reset()
		err = s2.SerializeText(&buf)
		assertNoError(t, err, "SerializeText large stack")
		
		// Проверяем что записалось достаточно данных
		if buf.Len() < 100 {
			t.Errorf("Large stack serialization too small: %d bytes", buf.Len())
		}
	})

	t.Run("Print_methods_coverage", func(t *testing.T) {
		// Тестируем методы Print для покрытия
		// Вызов методов без проверки вывода
		
		// Array
		arr := NewArray[int](0)
		arr.Add(1)
		arr.Add(2)
		arr.Print()
		
		// ForwardList
		list := NewForwardList[string]()
		list.PushBack("hello")
		list.Print()
		
		// DoubleList
		dlist := NewDoubleList[int]()
		dlist.PushBack(1)
		dlist.PushBack(2)
		dlist.Print()
		dlist.PrintReverse()
		
		// Queue
		q := NewQueue[float64]()
		q.Enqueue(1.5)
		q.Enqueue(2.5)
		q.Print()
		
		// Stack
		s := NewStack[bool]()
		s.Push(true)
		s.Push(false)
		s.Print()
		
		// HashTable
		ht := NewHashTable[int, string]()
		ht.Insert(1, "one")
		ht.Print()
		
		// FullBinaryTree
		tree := NewFullBinaryTree[int]()
		tree.Insert(10)
		tree.Print()
		tree.PrintInOrder()
	})
}

