cmake_minimum_required(VERSION 3.16)

project(olj_jp_vbyte LANGUAGES CXX)

add_library(olj_jp_vbyte INTERFACE)

target_include_directories(
    olj_jp_vbyte
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_jp_vbyte INTERFACE cxx_std_17)

add_executable(jp_vbyte_example examples/main.cpp)
target_link_libraries(jp_vbyte_example PRIVATE olj_jp_vbyte)

option(OLJ_JP_VBYTE_BUILD_TESTS "Build jp_vbyte tests" ON)

if(OLJ_JP_VBYTE_BUILD_TESTS)
    enable_testing()

    add_executable(jp_vbyte_test tests/test_jp_vbyte.cpp)
    target_link_libraries(jp_vbyte_test PRIVATE olj_jp_vbyte)

    add_test(NAME jp_vbyte_test COMMAND jp_vbyte_test)
endif()
