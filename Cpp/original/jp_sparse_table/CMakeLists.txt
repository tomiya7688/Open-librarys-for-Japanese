cmake_minimum_required(VERSION 3.16)

project(olj_jp_sparse_table LANGUAGES CXX)

add_library(olj_jp_sparse_table INTERFACE)

target_include_directories(
    olj_jp_sparse_table
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_jp_sparse_table INTERFACE cxx_std_17)

add_executable(jp_sparse_table_example examples/main.cpp)
target_link_libraries(jp_sparse_table_example PRIVATE olj_jp_sparse_table)

option(OLJ_JP_SPARSE_TABLE_BUILD_TESTS "Build jp_sparse_table tests" ON)

if(OLJ_JP_SPARSE_TABLE_BUILD_TESTS)
    enable_testing()

    add_executable(jp_sparse_table_test tests/test_jp_sparse_table.cpp)
    target_link_libraries(jp_sparse_table_test PRIVATE olj_jp_sparse_table)

    add_test(NAME jp_sparse_table_test COMMAND jp_sparse_table_test)
endif()
