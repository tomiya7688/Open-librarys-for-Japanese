cmake_minimum_required(VERSION 3.16)

project(olj_jp_interval_tree LANGUAGES CXX)

add_library(olj_jp_interval_tree INTERFACE)

target_include_directories(
    olj_jp_interval_tree
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_jp_interval_tree INTERFACE cxx_std_17)

add_executable(jp_interval_tree_example examples/main.cpp)
target_link_libraries(jp_interval_tree_example PRIVATE olj_jp_interval_tree)

option(OLJ_JP_INTERVAL_TREE_BUILD_TESTS "Build jp_interval_tree tests" ON)

if(OLJ_JP_INTERVAL_TREE_BUILD_TESTS)
    enable_testing()

    add_executable(jp_interval_tree_test tests/test_jp_interval_tree.cpp)
    target_link_libraries(jp_interval_tree_test PRIVATE olj_jp_interval_tree)

    add_test(NAME jp_interval_tree_test COMMAND jp_interval_tree_test)
endif()
