// coverage_wrapper.cpp
#include "Array.h"
#include "ForwardList.h"
#include "DoubleList.h"
#include "Queue.h"
#include "Stack.h"
#include "HashTable.h"
#include "FullBinaryTree.h"

// Явные инстанциации шаблонов
template class Array<int>;
template class Array<std::string>;
template class Array<double>;

template class ForwardList<int>;
template class ForwardList<std::string>;
template class ForwardList<double>;

template class DoubleList<int>;
template class DoubleList<std::string>;
template class DoubleList<double>;

template class Queue<int>;
template class Queue<std::string>;
template class Queue<double>;

template class Stack<int>;
template class Stack<std::string>;
template class Stack<double>;

template class HashTable<int, int>;
template class HashTable<int, std::string>;
template class HashTable<std::string, int>;
template class HashTable<std::string, std::string>;

template class FullBinaryTree<int>;
template class FullBinaryTree<std::string>;
template class FullBinaryTree<double>;
