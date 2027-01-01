cmake_minimum_required(VERSION 3.16)

project(olj_jp_xorshift64 LANGUAGES CXX)

add_library(olj_jp_xorshift64 INTERFACE)

target_include_directories(
    olj_jp_xorshift64
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_jp_xorshift64 INTERFACE cxx_std_17)

add_executable(jp_xorshift64_example examples/main.cpp)
target_link_libraries(jp_xorshift64_example PRIVATE olj_jp_xorshift64)

option(OLJ_JP_XORSHIFT64_BUILD_TESTS "Build jp_xorshift64 tests" ON)

if(OLJ_JP_XORSHIFT64_BUILD_TESTS)
    enable_testing()

    add_executable(jp_xorshift64_test tests/test_jp_xorshift64.cpp)
    target_link_libraries(jp_xorshift64_test PRIVATE olj_jp_xorshift64)

    add_test(NAME jp_xorshift64_test COMMAND jp_xorshift64_test)
endif()
