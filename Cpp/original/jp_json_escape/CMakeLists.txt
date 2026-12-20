cmake_minimum_required(VERSION 3.16)

project(olj_jp_json_escape LANGUAGES CXX)

add_library(olj_jp_json_escape INTERFACE)

target_include_directories(
    olj_jp_json_escape
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_jp_json_escape INTERFACE cxx_std_17)

add_executable(jp_json_escape_example examples/main.cpp)
target_link_libraries(jp_json_escape_example PRIVATE olj_jp_json_escape)

option(OLJ_JP_JSON_ESCAPE_BUILD_TESTS "Build jp_json_escape tests" ON)

if(OLJ_JP_JSON_ESCAPE_BUILD_TESTS)
    enable_testing()

    add_executable(jp_json_escape_test tests/test_jp_json_escape.cpp)
    target_link_libraries(jp_json_escape_test PRIVATE olj_jp_json_escape)

    add_test(NAME jp_json_escape_test COMMAND jp_json_escape_test)
endif()
