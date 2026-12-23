cmake_minimum_required(VERSION 3.16)

project(olj_jp_kasai_lcp LANGUAGES CXX)

add_library(olj_jp_kasai_lcp INTERFACE)

target_include_directories(
    olj_jp_kasai_lcp
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_jp_kasai_lcp INTERFACE cxx_std_17)

add_executable(jp_kasai_lcp_example examples/main.cpp)
target_link_libraries(jp_kasai_lcp_example PRIVATE olj_jp_kasai_lcp olj_jp_suffix_array)

option(OLJ_JP_KASAI_LCP_BUILD_TESTS "Build jp_kasai_lcp tests" ON)

if(OLJ_JP_KASAI_LCP_BUILD_TESTS)
    enable_testing()

    add_executable(jp_kasai_lcp_test tests/test_jp_kasai_lcp.cpp)
    target_link_libraries(jp_kasai_lcp_test PRIVATE olj_jp_kasai_lcp olj_jp_suffix_array)

    add_test(NAME jp_kasai_lcp_test COMMAND jp_kasai_lcp_test)
endif()
