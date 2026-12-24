cmake_minimum_required(VERSION 3.16)

project(olj_jp_rle LANGUAGES CXX)

add_library(olj_jp_rle INTERFACE)

target_include_directories(
    olj_jp_rle
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_jp_rle INTERFACE cxx_std_17)

add_executable(jp_rle_example examples/main.cpp)
target_link_libraries(jp_rle_example PRIVATE olj_jp_rle)

option(OLJ_JP_RLE_BUILD_TESTS "Build jp_rle tests" ON)

if(OLJ_JP_RLE_BUILD_TESTS)
    enable_testing()

    add_executable(jp_rle_test tests/test_jp_rle.cpp)
    target_link_libraries(jp_rle_test PRIVATE olj_jp_rle)

    add_test(NAME jp_rle_test COMMAND jp_rle_test)
endif()
