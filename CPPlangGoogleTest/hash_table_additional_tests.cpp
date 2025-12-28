#include <gtest/gtest.h>
#include "HashTable.h"
#include <sstream>

// Тест для покрытия loadFactor()
TEST(HashTableCoverageTest, LoadFactorTest) {
    HashTable<int, int> table(4); // Маленький размер для проверки коэффициента
    
    EXPECT_DOUBLE_EQ(table.loadFactor(), 0.0); // Пустая таблица
    
    table.insert(1, 10);
    EXPECT_GT(table.loadFactor(), 0.0); // Должен быть > 0
    
    table.insert(2, 20);
    table.insert(3, 30);
    table.insert(4, 40);
    
    // При 4 элементах в 4 бакетах loadFactor = 1.0
    EXPECT_DOUBLE_EQ(table.loadFactor(), 1.0);
    
    // Проверяем, что рехеширование происходит при loadFactor > 0.75
    for (int i = 5; i < 20; ++i) {
        table.insert(i, i * 10);
    }
    EXPECT_LT(table.loadFactor(), 0.75); // После рехеширования должен быть < 0.75
}

// Тест для текстовой сериализации с простыми типами
TEST(HashTableCoverageTest, TextSerializationSimple) {
    HashTable<int, int> table;
    
    // Вставляем простые данные
    for (int i = 0; i < 10; ++i) {
        table.insert(i, i * 100);
    }
    
    // Сериализуем
    std::stringstream ss;
    table.serializeText(ss);
    
    // Десериализуем
    HashTable<int, int> table2;
    table2.deserializeText(ss);
    
    // Проверяем
    EXPECT_EQ(table2.getSize(), 10);
    for (int i = 0; i < 10; ++i) {
        EXPECT_TRUE(table2.find(i));
        EXPECT_EQ(table2.get(i), i * 100);
    }
}

// Тест для текстовой сериализации со строками (без специальных символов)
TEST(HashTableCoverageTest, TextSerializationStrings) {
    HashTable<std::string, std::string> table;
    
    table.insert("key1", "value1");
    table.insert("key2", "value2");
    table.insert("key3", "value3");
    
    std::stringstream ss;
    table.serializeText(ss);
    
    HashTable<std::string, std::string> table2;
    table2.deserializeText(ss);
    
    EXPECT_EQ(table2.getSize(), 3);
    EXPECT_EQ(table2.get("key1"), "value1");
    EXPECT_EQ(table2.get("key2"), "value2");
    EXPECT_EQ(table2.get("key3"), "value3");
}

// Тест для edge case - пустая таблица
TEST(HashTableCoverageTest, EmptyTableSerialization) {
    HashTable<int, int> table;
    
    // Текстовая сериализация пустой таблицы
    std::stringstream ss_text;
    table.serializeText(ss_text);
    
    HashTable<int, int> table2_text;
    table2_text.deserializeText(ss_text);
    EXPECT_TRUE(table2_text.isEmpty());
    
    // Бинарная сериализация пустой таблицы
    std::stringstream ss_bin;
    table.serializeBinary(ss_bin);
    
    HashTable<int, int> table2_bin;
    table2_bin.deserializeBinary(ss_bin);
    EXPECT_TRUE(table2_bin.isEmpty());
}

// Тест для operator[] с несуществующим ключом
TEST(HashTableCoverageTest, OperatorBracketNonExisting) {
    HashTable<std::string, int> table;
    
    // operator[] должен создать запись с дефолтным значением
    int& value = table["non_existing_key"];
    EXPECT_EQ(value, 0); // Дефолтное значение для int
    EXPECT_EQ(table.getSize(), 1);
    
    // Модификация через operator[]
    table["non_existing_key"] = 42;
    EXPECT_EQ(table["non_existing_key"], 42);
}

// Тест для метода getBucketCount()
TEST(HashTableCoverageTest, BucketCountTest) {
    HashTable<int, int> table_default;
    EXPECT_GT(table_default.getBucketCount(), 0); // Дефолтный конструктор
    
    HashTable<int, int> table_custom(64);
    EXPECT_EQ(table_custom.getBucketCount(), 64);
    
    // Проверяем, что рехеширование меняет количество бакетов
    HashTable<int, int> table_small(4);
    size_t initial_buckets = table_small.getBucketCount();
    
    // Добавляем много элементов для рехеширования
    for (int i = 0; i < 100; ++i) {
        table_small.insert(i, i);
    }
    
    EXPECT_GT(table_small.getBucketCount(), initial_buckets);
}

// Тест для конструктора с размером
TEST(HashTableCoverageTest, ConstructorWithSize) {
    HashTable<int, std::string> table(128);
    EXPECT_EQ(table.getBucketCount(), 128);
    EXPECT_TRUE(table.isEmpty());
    
    // Конструктор с нулевым размером (должен использовать дефолтный)
    HashTable<int, std::string> table_zero(0);
    EXPECT_GT(table_zero.getBucketCount(), 0); // Должен быть дефолтный размер
}

// Тест для clear() - проверяем, что bucket_count сохраняется
TEST(HashTableCoverageTest, ClearPreservesBucketCount) {
    HashTable<int, std::string> table(32);
    
    // Заполняем
    for (int i = 0; i < 100; ++i) {
        table.insert(i, "value");
    }
    
    size_t buckets_before = table.getBucketCount();
    table.clear();
    size_t buckets_after = table.getBucketCount();
    
    EXPECT_EQ(buckets_before, buckets_after);
    EXPECT_TRUE(table.isEmpty());
}

// Тест для find() с константным объектом
TEST(HashTableCoverageTest, ConstFindTest) {
    HashTable<int, std::string> table;
    table.insert(1, "one");
    table.insert(2, "two");
    
    const HashTable<int, std::string>& const_table = table;
    
    EXPECT_TRUE(const_table.find(1));
    EXPECT_TRUE(const_table.find(2));
    EXPECT_FALSE(const_table.find(999));
    
    // Проверяем const get
    EXPECT_EQ(const_table.get(1), "one");
    EXPECT_EQ(const_table.get(2), "two");
}
