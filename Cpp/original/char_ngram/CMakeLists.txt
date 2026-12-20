cmake_minimum_required(VERSION 3.16)

project(olj_char_ngram LANGUAGES CXX)

add_library(olj_char_ngram INTERFACE)

target_include_directories(
    olj_char_ngram
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_char_ngram INTERFACE cxx_std_17)

add_executable(char_ngram_example examples/main.cpp)
target_link_libraries(char_ngram_example PRIVATE olj_char_ngram)

option(OLJ_CHAR_NGRAM_BUILD_TESTS "Build char_ngram tests" ON)

if(OLJ_CHAR_NGRAM_BUILD_TESTS)
    enable_testing()

    add_executable(char_ngram_test tests/test_char_ngram.cpp)
    target_link_libraries(char_ngram_test PRIVATE olj_char_ngram)

    add_test(NAME char_ngram_test COMMAND char_ngram_test)
endif()
