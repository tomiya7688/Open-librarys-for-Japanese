cmake_minimum_required(VERSION 3.16)

project(olj_jp_count_min_sketch LANGUAGES CXX)

add_library(olj_jp_count_min_sketch INTERFACE)

target_include_directories(
    olj_jp_count_min_sketch
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_jp_count_min_sketch INTERFACE cxx_std_17)

add_executable(jp_count_min_sketch_example examples/main.cpp)
target_link_libraries(jp_count_min_sketch_example PRIVATE olj_jp_count_min_sketch)

option(OLJ_JP_COUNT_MIN_SKETCH_BUILD_TESTS "Build jp_count_min_sketch tests" ON)

if(OLJ_JP_COUNT_MIN_SKETCH_BUILD_TESTS)
    enable_testing()

    add_executable(jp_count_min_sketch_test tests/test_jp_count_min_sketch.cpp)
    target_link_libraries(jp_count_min_sketch_test PRIVATE olj_jp_count_min_sketch)

    add_test(NAME jp_count_min_sketch_test COMMAND jp_count_min_sketch_test)
endif()
