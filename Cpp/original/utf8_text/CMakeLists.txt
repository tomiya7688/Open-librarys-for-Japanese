cmake_minimum_required(VERSION 3.16)

project(olj_utf8_text LANGUAGES CXX)

add_library(olj_utf8_text INTERFACE)

target_include_directories(
    olj_utf8_text
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_utf8_text INTERFACE cxx_std_17)

add_executable(utf8_text_example examples/main.cpp)
target_link_libraries(utf8_text_example PRIVATE olj_utf8_text)

option(OLJ_UTF8_TEXT_BUILD_TESTS "Build utf8_text tests" ON)

if(OLJ_UTF8_TEXT_BUILD_TESTS)
    enable_testing()

    add_executable(utf8_text_test tests/test_utf8_text.cpp)
    target_link_libraries(utf8_text_test PRIVATE olj_utf8_text)

    add_test(NAME utf8_text_test COMMAND utf8_text_test)
endif()
