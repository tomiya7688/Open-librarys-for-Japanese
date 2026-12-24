cmake_minimum_required(VERSION 3.16)

project(olj_jp_lcs LANGUAGES CXX)

add_library(olj_jp_lcs INTERFACE)

target_include_directories(
    olj_jp_lcs
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_jp_lcs INTERFACE cxx_std_17)

add_executable(jp_lcs_example examples/main.cpp)
target_link_libraries(jp_lcs_example PRIVATE olj_jp_lcs)

option(OLJ_JP_LCS_BUILD_TESTS "Build jp_lcs tests" ON)

if(OLJ_JP_LCS_BUILD_TESTS)
    enable_testing()

    add_executable(jp_lcs_test tests/test_jp_lcs.cpp)
    target_link_libraries(jp_lcs_test PRIVATE olj_jp_lcs)

    add_test(NAME jp_lcs_test COMMAND jp_lcs_test)
endif()
