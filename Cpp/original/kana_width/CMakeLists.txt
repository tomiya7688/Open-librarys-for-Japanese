cmake_minimum_required(VERSION 3.16)

project(olj_kana_width LANGUAGES CXX)

add_library(olj_kana_width INTERFACE)

target_include_directories(
    olj_kana_width
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_kana_width INTERFACE cxx_std_17)

add_executable(kana_width_example examples/main.cpp)
target_link_libraries(kana_width_example PRIVATE olj_kana_width)

option(OLJ_KANA_WIDTH_BUILD_TESTS "Build kana_width tests" ON)

if(OLJ_KANA_WIDTH_BUILD_TESTS)
    enable_testing()

    add_executable(kana_width_test tests/test_kana_width.cpp)
    target_link_libraries(kana_width_test PRIVATE olj_kana_width)

    add_test(NAME kana_width_test COMMAND kana_width_test)
endif()
