cmake_minimum_required(VERSION 3.16)

project(olj_jp_mtf LANGUAGES CXX)

add_library(olj_jp_mtf INTERFACE)

target_include_directories(
    olj_jp_mtf
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_jp_mtf INTERFACE cxx_std_17)

add_executable(jp_mtf_example examples/main.cpp)
target_link_libraries(jp_mtf_example PRIVATE olj_jp_mtf)

option(OLJ_JP_MTF_BUILD_TESTS "Build jp_mtf tests" ON)

if(OLJ_JP_MTF_BUILD_TESTS)
    enable_testing()

    add_executable(jp_mtf_test tests/test_jp_mtf.cpp)
    target_link_libraries(jp_mtf_test PRIVATE olj_jp_mtf)

    add_test(NAME jp_mtf_test COMMAND jp_mtf_test)
endif()
