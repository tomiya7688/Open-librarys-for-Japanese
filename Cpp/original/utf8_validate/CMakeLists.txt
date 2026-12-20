cmake_minimum_required(VERSION 3.16)

project(olj_utf8_validate LANGUAGES CXX)

add_library(olj_utf8_validate INTERFACE)

target_include_directories(
    olj_utf8_validate
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_utf8_validate INTERFACE cxx_std_17)

add_executable(utf8_validate_example examples/main.cpp)
target_link_libraries(utf8_validate_example PRIVATE olj_utf8_validate)

option(OLJ_UTF8_VALIDATE_BUILD_TESTS "Build utf8_validate tests" ON)

if(OLJ_UTF8_VALIDATE_BUILD_TESTS)
    enable_testing()

    add_executable(utf8_validate_test tests/test_utf8_validate.cpp)
    target_link_libraries(utf8_validate_test PRIVATE olj_utf8_validate)

    add_test(NAME utf8_validate_test COMMAND utf8_validate_test)
endif()
