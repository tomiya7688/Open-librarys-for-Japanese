cmake_minimum_required(VERSION 3.16)

project(olj_jp_lz77 LANGUAGES CXX)

add_library(olj_jp_lz77 INTERFACE)

target_include_directories(
    olj_jp_lz77
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_jp_lz77 INTERFACE cxx_std_17)

add_executable(jp_lz77_example examples/main.cpp)
target_link_libraries(jp_lz77_example PRIVATE olj_jp_lz77)

option(OLJ_JP_LZ77_BUILD_TESTS "Build jp_lz77 tests" ON)

if(OLJ_JP_LZ77_BUILD_TESTS)
    enable_testing()

    add_executable(jp_lz77_test tests/test_jp_lz77.cpp)
    target_link_libraries(jp_lz77_test PRIVATE olj_jp_lz77)

    add_test(NAME jp_lz77_test COMMAND jp_lz77_test)
endif()
