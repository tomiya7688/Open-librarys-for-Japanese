cmake_minimum_required(VERSION 3.16)

project(olj_jp_suffix_array LANGUAGES CXX)

add_library(olj_jp_suffix_array INTERFACE)

target_include_directories(
    olj_jp_suffix_array
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_jp_suffix_array INTERFACE cxx_std_17)

add_executable(jp_suffix_array_example examples/main.cpp)
target_link_libraries(jp_suffix_array_example PRIVATE olj_jp_suffix_array)

option(OLJ_JP_SUFFIX_ARRAY_BUILD_TESTS "Build jp_suffix_array tests" ON)

if(OLJ_JP_SUFFIX_ARRAY_BUILD_TESTS)
    enable_testing()

    add_executable(jp_suffix_array_test tests/test_jp_suffix_array.cpp)
    target_link_libraries(jp_suffix_array_test PRIVATE olj_jp_suffix_array)

    add_test(NAME jp_suffix_array_test COMMAND jp_suffix_array_test)
endif()
