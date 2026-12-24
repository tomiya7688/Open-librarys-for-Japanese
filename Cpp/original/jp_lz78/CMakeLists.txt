cmake_minimum_required(VERSION 3.16)

project(olj_jp_lz78 LANGUAGES CXX)

add_library(olj_jp_lz78 INTERFACE)

target_include_directories(
    olj_jp_lz78
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_jp_lz78 INTERFACE cxx_std_17)

add_executable(jp_lz78_example examples/main.cpp)
target_link_libraries(jp_lz78_example PRIVATE olj_jp_lz78)

option(OLJ_JP_LZ78_BUILD_TESTS "Build jp_lz78 tests" ON)

if(OLJ_JP_LZ78_BUILD_TESTS)
    enable_testing()

    add_executable(jp_lz78_test tests/test_jp_lz78.cpp)
    target_link_libraries(jp_lz78_test PRIVATE olj_jp_lz78)

    add_test(NAME jp_lz78_test COMMAND jp_lz78_test)
endif()
