cmake_minimum_required(VERSION 3.16)

project(olj_jp_adler32 LANGUAGES CXX)

add_library(olj_jp_adler32 INTERFACE)

target_include_directories(
    olj_jp_adler32
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_jp_adler32 INTERFACE cxx_std_17)

add_executable(jp_adler32_example examples/main.cpp)
target_link_libraries(jp_adler32_example PRIVATE olj_jp_adler32)

option(OLJ_JP_ADLER32_BUILD_TESTS "Build jp_adler32 tests" ON)

if(OLJ_JP_ADLER32_BUILD_TESTS)
    enable_testing()

    add_executable(jp_adler32_test tests/test_jp_adler32.cpp)
    target_link_libraries(jp_adler32_test PRIVATE olj_jp_adler32)

    add_test(NAME jp_adler32_test COMMAND jp_adler32_test)
endif()
