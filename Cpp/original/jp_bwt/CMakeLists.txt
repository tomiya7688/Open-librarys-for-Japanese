cmake_minimum_required(VERSION 3.16)

project(olj_jp_bwt LANGUAGES CXX)

add_library(olj_jp_bwt INTERFACE)

target_include_directories(
    olj_jp_bwt
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_jp_bwt INTERFACE cxx_std_17)

add_executable(jp_bwt_example examples/main.cpp)
target_link_libraries(jp_bwt_example PRIVATE olj_jp_bwt)

option(OLJ_JP_BWT_BUILD_TESTS "Build jp_bwt tests" ON)

if(OLJ_JP_BWT_BUILD_TESTS)
    enable_testing()

    add_executable(jp_bwt_test tests/test_jp_bwt.cpp)
    target_link_libraries(jp_bwt_test PRIVATE olj_jp_bwt)

    add_test(NAME jp_bwt_test COMMAND jp_bwt_test)
endif()
