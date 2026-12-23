cmake_minimum_required(VERSION 3.16)

project(olj_jp_reservoir_sample LANGUAGES CXX)

add_library(olj_jp_reservoir_sample INTERFACE)

target_include_directories(
    olj_jp_reservoir_sample
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_jp_reservoir_sample INTERFACE cxx_std_17)

add_executable(jp_reservoir_sample_example examples/main.cpp)
target_link_libraries(jp_reservoir_sample_example PRIVATE olj_jp_reservoir_sample)

option(OLJ_JP_RESERVOIR_SAMPLE_BUILD_TESTS "Build jp_reservoir_sample tests" ON)

if(OLJ_JP_RESERVOIR_SAMPLE_BUILD_TESTS)
    enable_testing()

    add_executable(jp_reservoir_sample_test tests/test_jp_reservoir_sample.cpp)
    target_link_libraries(jp_reservoir_sample_test PRIVATE olj_jp_reservoir_sample)

    add_test(NAME jp_reservoir_sample_test COMMAND jp_reservoir_sample_test)
endif()
