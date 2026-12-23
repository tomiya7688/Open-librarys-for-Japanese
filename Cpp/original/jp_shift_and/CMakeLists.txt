cmake_minimum_required(VERSION 3.16)

project(olj_jp_shift_and LANGUAGES CXX)

add_library(olj_jp_shift_and INTERFACE)

target_include_directories(
    olj_jp_shift_and
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_jp_shift_and INTERFACE cxx_std_17)

add_executable(jp_shift_and_example examples/main.cpp)
target_link_libraries(jp_shift_and_example PRIVATE olj_jp_shift_and)

option(OLJ_JP_SHIFT_AND_BUILD_TESTS "Build jp_shift_and tests" ON)

if(OLJ_JP_SHIFT_AND_BUILD_TESTS)
    enable_testing()

    add_executable(jp_shift_and_test tests/test_jp_shift_and.cpp)
    target_link_libraries(jp_shift_and_test PRIVATE olj_jp_shift_and)

    add_test(NAME jp_shift_and_test COMMAND jp_shift_and_test)
endif()
