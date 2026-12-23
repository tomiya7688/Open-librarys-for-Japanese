cmake_minimum_required(VERSION 3.16)

project(olj_jp_aho_corasick LANGUAGES CXX)

add_library(olj_jp_aho_corasick INTERFACE)

target_include_directories(
    olj_jp_aho_corasick
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_jp_aho_corasick INTERFACE cxx_std_17)

add_executable(jp_aho_corasick_example examples/main.cpp)
target_link_libraries(jp_aho_corasick_example PRIVATE olj_jp_aho_corasick)

option(OLJ_JP_AHO_CORASICK_BUILD_TESTS "Build jp_aho_corasick tests" ON)

if(OLJ_JP_AHO_CORASICK_BUILD_TESTS)
    enable_testing()

    add_executable(jp_aho_corasick_test tests/test_jp_aho_corasick.cpp)
    target_link_libraries(jp_aho_corasick_test PRIVATE olj_jp_aho_corasick)

    add_test(NAME jp_aho_corasick_test COMMAND jp_aho_corasick_test)
endif()
