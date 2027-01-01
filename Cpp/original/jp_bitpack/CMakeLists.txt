cmake_minimum_required(VERSION 3.16)

project(olj_jp_bitpack LANGUAGES CXX)

add_library(olj_jp_bitpack INTERFACE)

target_include_directories(
    olj_jp_bitpack
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_jp_bitpack INTERFACE cxx_std_17)

add_executable(jp_bitpack_example examples/main.cpp)
target_link_libraries(jp_bitpack_example PRIVATE olj_jp_bitpack)

option(OLJ_JP_BITPACK_BUILD_TESTS "Build jp_bitpack tests" ON)

if(OLJ_JP_BITPACK_BUILD_TESTS)
    enable_testing()

    add_executable(jp_bitpack_test tests/test_jp_bitpack.cpp)
    target_link_libraries(jp_bitpack_test PRIVATE olj_jp_bitpack)

    add_test(NAME jp_bitpack_test COMMAND jp_bitpack_test)
endif()
