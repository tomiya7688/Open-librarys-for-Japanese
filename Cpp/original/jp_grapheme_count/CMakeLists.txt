cmake_minimum_required(VERSION 3.16)

project(olj_jp_grapheme_count LANGUAGES CXX)

add_library(olj_jp_grapheme_count INTERFACE)

target_include_directories(
    olj_jp_grapheme_count
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_jp_grapheme_count INTERFACE cxx_std_17)

add_executable(jp_grapheme_count_example examples/main.cpp)
target_link_libraries(jp_grapheme_count_example PRIVATE olj_jp_grapheme_count)

option(OLJ_JP_GRAPHEME_COUNT_BUILD_TESTS "Build jp_grapheme_count tests" ON)

if(OLJ_JP_GRAPHEME_COUNT_BUILD_TESTS)
    enable_testing()

    add_executable(jp_grapheme_count_test tests/test_jp_grapheme_count.cpp)
    target_link_libraries(jp_grapheme_count_test PRIVATE olj_jp_grapheme_count)

    add_test(NAME jp_grapheme_count_test COMMAND jp_grapheme_count_test)
endif()
