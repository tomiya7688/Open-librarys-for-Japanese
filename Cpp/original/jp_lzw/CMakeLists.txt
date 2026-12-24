cmake_minimum_required(VERSION 3.16)

project(olj_jp_lzw LANGUAGES CXX)

add_library(olj_jp_lzw INTERFACE)

target_include_directories(
    olj_jp_lzw
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_jp_lzw INTERFACE cxx_std_17)

add_executable(jp_lzw_example examples/main.cpp)
target_link_libraries(jp_lzw_example PRIVATE olj_jp_lzw)

option(OLJ_JP_LZW_BUILD_TESTS "Build jp_lzw tests" ON)

if(OLJ_JP_LZW_BUILD_TESTS)
    enable_testing()

    add_executable(jp_lzw_test tests/test_jp_lzw.cpp)
    target_link_libraries(jp_lzw_test PRIVATE olj_jp_lzw)

    add_test(NAME jp_lzw_test COMMAND jp_lzw_test)
endif()
