cmake_minimum_required(VERSION 3.16)

project(olj_jp_morton LANGUAGES CXX)

add_library(olj_jp_morton INTERFACE)

target_include_directories(
    olj_jp_morton
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_jp_morton INTERFACE cxx_std_17)

add_executable(jp_morton_example examples/main.cpp)
target_link_libraries(jp_morton_example PRIVATE olj_jp_morton)

option(OLJ_JP_MORTON_BUILD_TESTS "Build jp_morton tests" ON)

if(OLJ_JP_MORTON_BUILD_TESTS)
    enable_testing()

    add_executable(jp_morton_test tests/test_jp_morton.cpp)
    target_link_libraries(jp_morton_test PRIVATE olj_jp_morton)

    add_test(NAME jp_morton_test COMMAND jp_morton_test)
endif()
