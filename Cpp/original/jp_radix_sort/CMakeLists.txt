cmake_minimum_required(VERSION 3.16)

project(olj_jp_radix_sort LANGUAGES CXX)

add_library(olj_jp_radix_sort INTERFACE)

target_include_directories(
    olj_jp_radix_sort
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_jp_radix_sort INTERFACE cxx_std_17)

add_executable(jp_radix_sort_example examples/main.cpp)
target_link_libraries(jp_radix_sort_example PRIVATE olj_jp_radix_sort)

option(OLJ_JP_RADIX_SORT_BUILD_TESTS "Build jp_radix_sort tests" ON)

if(OLJ_JP_RADIX_SORT_BUILD_TESTS)
    enable_testing()

    add_executable(jp_radix_sort_test tests/test_jp_radix_sort.cpp)
    target_link_libraries(jp_radix_sort_test PRIVATE olj_jp_radix_sort)

    add_test(NAME jp_radix_sort_test COMMAND jp_radix_sort_test)
endif()
