#include <gtest/gtest.h>
#include "HashTable.h"
#include <sstream>

TEST(HashTableCoverageTest, LoadFactorTest) {
    HashTable<int, int> table(4);
    EXPECT_DOUBLE_EQ(table.loadFactor(), 0.0);
    
    table.insert(1, 10);
    EXPECT_GT(table.loadFactor(), 0.0);
    
    table.insert(2, 20);
    table.insert(3, 30);
    table.insert(4, 40);
    EXPECT_DOUBLE_EQ(table.loadFactor(), 1.0);
    
    for (int i = 5; i < 20; ++i) {
        table.insert(i, i * 10);
    }
    EXPECT_LT(table.loadFactor(), 0.75);
}

TEST(HashTableCoverageTest, TextSerializationSimple) {
    HashTable<int, int> table;
    for (int i = 0; i < 10; ++i) {
        table.insert(i, i * 100);
    }
    
    std::stringstream ss;
    table.serializeText(ss);
    
    HashTable<int, int> table2;
    table2.deserializeText(ss);
    
    EXPECT_EQ(table2.getSize(), 10);
    for (int i = 0; i < 10; ++i) {
        EXPECT_TRUE(table2.find(i));
        EXPECT_EQ(table2.get(i), i * 100);
    }
}

TEST(HashTableCoverageTest, EmptyTableSerialization) {
    HashTable<int, int> table;
    
    std::stringstream ss_text;
    table.serializeText(ss_text);
    
    HashTable<int, int> table2_text;
    table2_text.deserializeText(ss_text);
    EXPECT_TRUE(table2_text.isEmpty());
    
    std::stringstream ss_bin;
    table.serializeBinary(ss_bin);
    
    HashTable<int, int> table2_bin;
    table2_bin.deserializeBinary(ss_bin);
    EXPECT_TRUE(table2_bin.isEmpty());
}

TEST(HashTableCoverageTest, OperatorBracketNonExisting) {
    HashTable<std::string, int> table;
    int& value = table["non_existing_key"];
    EXPECT_EQ(value, 0);
    EXPECT_EQ(table.getSize(), 1);
    
    table["non_existing_key"] = 42;
    EXPECT_EQ(table["non_existing_key"], 42);
}

TEST(HashTableCoverageTest, BucketCountTest) {
    HashTable<int, int> table_default;
    EXPECT_GT(table_default.getBucketCount(), 0);
    
    HashTable<int, int> table_custom(64);
    EXPECT_EQ(table_custom.getBucketCount(), 64);
    
    HashTable<int, int> table_small(4);
    size_t initial_buckets = table_small.getBucketCount();
    
    for (int i = 0; i < 100; ++i) {
        table_small.insert(i, i);
    }
    
    EXPECT_GT(table_small.getBucketCount(), initial_buckets);
}

TEST(HashTableCoverageTest, ConstructorWithSize) {
    HashTable<int, std::string> table(128);
    EXPECT_EQ(table.getBucketCount(), 128);
    EXPECT_TRUE(table.isEmpty());
    
    HashTable<int, std::string> table_zero(0);
    EXPECT_GT(table_zero.getBucketCount(), 0);
}

TEST(HashTableCoverageTest, ClearPreservesBucketCount) {
    HashTable<int, std::string> table(32);
    
    for (int i = 0; i < 100; ++i) {
        table.insert(i, "value");
    }
    
    size_t buckets_before = table.getBucketCount();
    table.clear();
    size_t buckets_after = table.getBucketCount();
    
    EXPECT_EQ(buckets_before, buckets_after);
    EXPECT_TRUE(table.isEmpty());
}

TEST(HashTableCoverageTest, ConstFindTest) {
    HashTable<int, std::string> table;
    table.insert(1, "one");
    table.insert(2, "two");
    
    const HashTable<int, std::string>& const_table = table;
    
    EXPECT_TRUE(const_table.find(1));
    EXPECT_TRUE(const_table.find(2));
    EXPECT_FALSE(const_table.find(999));
    
    EXPECT_EQ(const_table.get(1), "one");
    EXPECT_EQ(const_table.get(2), "two");
}
