cmake_minimum_required(VERSION 3.16)

project(olj_jp_gray_code LANGUAGES CXX)

add_library(olj_jp_gray_code INTERFACE)

target_include_directories(
    olj_jp_gray_code
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_jp_gray_code INTERFACE cxx_std_17)

add_executable(jp_gray_code_example examples/main.cpp)
target_link_libraries(jp_gray_code_example PRIVATE olj_jp_gray_code)

option(OLJ_JP_GRAY_CODE_BUILD_TESTS "Build jp_gray_code tests" ON)

if(OLJ_JP_GRAY_CODE_BUILD_TESTS)
    enable_testing()

    add_executable(jp_gray_code_test tests/test_jp_gray_code.cpp)
    target_link_libraries(jp_gray_code_test PRIVATE olj_jp_gray_code)

    add_test(NAME jp_gray_code_test COMMAND jp_gray_code_test)
endif()
