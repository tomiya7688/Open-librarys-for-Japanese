cmake_minimum_required(VERSION 3.16)

project(olj_jp_bit_rank LANGUAGES CXX)

add_library(olj_jp_bit_rank INTERFACE)

target_include_directories(
    olj_jp_bit_rank
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_jp_bit_rank INTERFACE cxx_std_17)

add_executable(jp_bit_rank_example examples/main.cpp)
target_link_libraries(jp_bit_rank_example PRIVATE olj_jp_bit_rank)

option(OLJ_JP_BIT_RANK_BUILD_TESTS "Build jp_bit_rank tests" ON)

if(OLJ_JP_BIT_RANK_BUILD_TESTS)
    enable_testing()

    add_executable(jp_bit_rank_test tests/test_jp_bit_rank.cpp)
    target_link_libraries(jp_bit_rank_test PRIVATE olj_jp_bit_rank)

    add_test(NAME jp_bit_rank_test COMMAND jp_bit_rank_test)
endif()
