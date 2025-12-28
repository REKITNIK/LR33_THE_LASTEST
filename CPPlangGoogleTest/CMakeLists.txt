cmake_minimum_required(VERSION 3.10)
project(OOPDataStructures VERSION 1.0.0)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# Опция для включения покрытия кода
option(ENABLE_COVERAGE "Enable code coverage reporting" OFF)

# Скачивание Google Test
include(FetchContent)
FetchContent_Declare(
  googletest
  GIT_REPOSITORY https://github.com/google/googletest.git
  GIT_TAG v1.14.0
)
FetchContent_MakeAvailable(googletest)

# Интерфейсная библиотека
add_library(data_structures INTERFACE)
target_include_directories(data_structures INTERFACE ${CMAKE_CURRENT_SOURCE_DIR})

# Тесты - отдельно настраиваем покрытие
add_executable(tests_gtest tests_oop_gtest.cpp)
target_link_libraries(tests_gtest PRIVATE GTest::gtest_main data_structures)

# Применяем флаги покрытия ТОЛЬКО к нашему исполняемому файлу
if(ENABLE_COVERAGE)
    message(STATUS "Code coverage enabled")
    
    if(CMAKE_CXX_COMPILER_ID STREQUAL "GNU")
        target_compile_options(tests_gtest PRIVATE --coverage)
        target_link_options(tests_gtest PRIVATE --coverage)
    elseif(CMAKE_CXX_COMPILER_ID MATCHES "Clang")
        target_compile_options(tests_gtest PRIVATE -fprofile-instr-generate -fcoverage-mapping)
        target_link_options(tests_gtest PRIVATE -fprofile-instr-generate -fcoverage-mapping)
    endif()
endif()

# Бенчмарки
add_executable(benchmark benchmark.cpp)
target_link_libraries(benchmark PRIVATE data_structures)

# Создаем скрипт для покрытия
configure_file(
    ${CMAKE_SOURCE_DIR}/run_coverage.sh
    ${CMAKE_BINARY_DIR}/run_coverage.sh
    @ONLY
)

# Опции компиляции для gcov
if(ENABLE_COVERAGE AND CMAKE_CXX_COMPILER_ID STREQUAL "GNU")
    # Добавляем уникальные флаги для избежания конфликтов
    add_compile_options(--coverage -fprofile-arcs -ftest-coverage -fprofile-update=atomic)
    add_link_options(--coverage -fprofile-arcs)
    
    # Устанавливаем переменные окружения для gcov
    set(ENV{GCOV_PREFIX} ${CMAKE_BINARY_DIR})
    set(ENV{GCOV_PREFIX_STRIP} 0)
endif()

# Цель для покрытия
add_custom_target(coverage
    COMMAND bash ${CMAKE_BINARY_DIR}/run_coverage.sh
    DEPENDS tests_gtest
    COMMENT "Running tests and generating coverage report"
    WORKING_DIRECTORY ${CMAKE_BINARY_DIR}
)

message(STATUS "Targets created:")
message(STATUS "  - tests_gtest (Google Test)")
message(STATUS "  - benchmark (performance tests)")
message(STATUS "  - coverage (code coverage report, use: cmake -DENABLE_COVERAGE=ON ..)")
