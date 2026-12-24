cmake_minimum_required(VERSION 3.16)

project(olj_jp_crc32 LANGUAGES CXX)

add_library(olj_jp_crc32 INTERFACE)

target_include_directories(
    olj_jp_crc32
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_jp_crc32 INTERFACE cxx_std_17)

add_executable(jp_crc32_example examples/main.cpp)
target_link_libraries(jp_crc32_example PRIVATE olj_jp_crc32)

option(OLJ_JP_CRC32_BUILD_TESTS "Build jp_crc32 tests" ON)

if(OLJ_JP_CRC32_BUILD_TESTS)
    enable_testing()

    add_executable(jp_crc32_test tests/test_jp_crc32.cpp)
    target_link_libraries(jp_crc32_test PRIVATE olj_jp_crc32)

    add_test(NAME jp_crc32_test COMMAND jp_crc32_test)
endif()
