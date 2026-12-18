cmake_minimum_required(VERSION 3.16)

project(olj_char_class LANGUAGES CXX)

add_library(olj_char_class INTERFACE)

target_include_directories(
    olj_char_class
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_char_class INTERFACE cxx_std_17)

add_executable(char_class_example examples/main.cpp)
target_link_libraries(char_class_example PRIVATE olj_char_class)

option(OLJ_CHAR_CLASS_BUILD_TESTS "Build char_class tests" ON)

if(OLJ_CHAR_CLASS_BUILD_TESTS)
    enable_testing()

    add_executable(char_class_test tests/test_char_class.cpp)
    target_link_libraries(char_class_test PRIVATE olj_char_class)

    add_test(NAME char_class_test COMMAND char_class_test)
endif()
