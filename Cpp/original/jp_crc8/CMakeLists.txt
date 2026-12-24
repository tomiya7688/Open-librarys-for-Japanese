cmake_minimum_required(VERSION 3.16)

project(olj_jp_crc8 LANGUAGES CXX)

add_library(olj_jp_crc8 INTERFACE)

target_include_directories(
    olj_jp_crc8
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_jp_crc8 INTERFACE cxx_std_17)

add_executable(jp_crc8_example examples/main.cpp)
target_link_libraries(jp_crc8_example PRIVATE olj_jp_crc8)

option(OLJ_JP_CRC8_BUILD_TESTS "Build jp_crc8 tests" ON)

if(OLJ_JP_CRC8_BUILD_TESTS)
    enable_testing()

    add_executable(jp_crc8_test tests/test_jp_crc8.cpp)
    target_link_libraries(jp_crc8_test PRIVATE olj_jp_crc8)

    add_test(NAME jp_crc8_test COMMAND jp_crc8_test)
endif()
