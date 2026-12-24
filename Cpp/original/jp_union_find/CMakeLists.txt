cmake_minimum_required(VERSION 3.16)

project(olj_jp_union_find LANGUAGES CXX)

add_library(olj_jp_union_find INTERFACE)

target_include_directories(
    olj_jp_union_find
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_jp_union_find INTERFACE cxx_std_17)

add_executable(jp_union_find_example examples/main.cpp)
target_link_libraries(jp_union_find_example PRIVATE olj_jp_union_find)

option(OLJ_JP_UNION_FIND_BUILD_TESTS "Build jp_union_find tests" ON)

if(OLJ_JP_UNION_FIND_BUILD_TESTS)
    enable_testing()

    add_executable(jp_union_find_test tests/test_jp_union_find.cpp)
    target_link_libraries(jp_union_find_test PRIVATE olj_jp_union_find)

    add_test(NAME jp_union_find_test COMMAND jp_union_find_test)
endif()
