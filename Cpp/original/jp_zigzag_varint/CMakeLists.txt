cmake_minimum_required(VERSION 3.16)

project(olj_jp_zigzag_varint LANGUAGES CXX)

add_library(olj_jp_zigzag_varint INTERFACE)

target_include_directories(
    olj_jp_zigzag_varint
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_jp_zigzag_varint INTERFACE cxx_std_17)

add_executable(jp_zigzag_varint_example examples/main.cpp)
target_link_libraries(jp_zigzag_varint_example PRIVATE olj_jp_zigzag_varint)

option(OLJ_JP_ZIGZAG_VARINT_BUILD_TESTS "Build jp_zigzag_varint tests" ON)

if(OLJ_JP_ZIGZAG_VARINT_BUILD_TESTS)
    enable_testing()

    add_executable(jp_zigzag_varint_test tests/test_jp_zigzag_varint.cpp)
    target_link_libraries(jp_zigzag_varint_test PRIVATE olj_jp_zigzag_varint)

    add_test(NAME jp_zigzag_varint_test COMMAND jp_zigzag_varint_test)
endif()
