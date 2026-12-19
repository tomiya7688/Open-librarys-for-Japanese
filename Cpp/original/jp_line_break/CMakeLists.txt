cmake_minimum_required(VERSION 3.16)

project(olj_jp_line_break LANGUAGES CXX)

add_library(olj_jp_line_break INTERFACE)

target_include_directories(
    olj_jp_line_break
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_jp_line_break INTERFACE cxx_std_17)

add_executable(jp_line_break_example examples/main.cpp)
target_link_libraries(jp_line_break_example PRIVATE olj_jp_line_break)

option(OLJ_JP_LINE_BREAK_BUILD_TESTS "Build jp_line_break tests" ON)

if(OLJ_JP_LINE_BREAK_BUILD_TESTS)
    enable_testing()

    add_executable(jp_line_break_test tests/test_jp_line_break.cpp)
    target_link_libraries(jp_line_break_test PRIVATE olj_jp_line_break)

    add_test(NAME jp_line_break_test COMMAND jp_line_break_test)
endif()
