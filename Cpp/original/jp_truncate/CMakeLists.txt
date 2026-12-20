cmake_minimum_required(VERSION 3.16)

project(olj_jp_truncate LANGUAGES CXX)

add_library(olj_jp_truncate INTERFACE)

target_include_directories(
    olj_jp_truncate
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_jp_truncate INTERFACE cxx_std_17)

add_executable(jp_truncate_example examples/main.cpp)
target_link_libraries(jp_truncate_example PRIVATE olj_jp_truncate)

option(OLJ_JP_TRUNCATE_BUILD_TESTS "Build jp_truncate tests" ON)

if(OLJ_JP_TRUNCATE_BUILD_TESTS)
    enable_testing()

    add_executable(jp_truncate_test tests/test_jp_truncate.cpp)
    target_link_libraries(jp_truncate_test PRIVATE olj_jp_truncate)

    add_test(NAME jp_truncate_test COMMAND jp_truncate_test)
endif()
