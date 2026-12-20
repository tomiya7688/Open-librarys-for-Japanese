cmake_minimum_required(VERSION 3.16)

project(olj_jp_bracket_check LANGUAGES CXX)

add_library(olj_jp_bracket_check INTERFACE)

target_include_directories(
    olj_jp_bracket_check
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_jp_bracket_check INTERFACE cxx_std_17)

add_executable(jp_bracket_check_example examples/main.cpp)
target_link_libraries(jp_bracket_check_example PRIVATE olj_jp_bracket_check)

option(OLJ_JP_BRACKET_CHECK_BUILD_TESTS "Build jp_bracket_check tests" ON)

if(OLJ_JP_BRACKET_CHECK_BUILD_TESTS)
    enable_testing()

    add_executable(jp_bracket_check_test tests/test_jp_bracket_check.cpp)
    target_link_libraries(jp_bracket_check_test PRIVATE olj_jp_bracket_check)

    add_test(NAME jp_bracket_check_test COMMAND jp_bracket_check_test)
endif()
