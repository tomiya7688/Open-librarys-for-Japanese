cmake_minimum_required(VERSION 3.16)

project(olj_jp_fenwick LANGUAGES CXX)

add_library(olj_jp_fenwick INTERFACE)

target_include_directories(
    olj_jp_fenwick
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_jp_fenwick INTERFACE cxx_std_17)

add_executable(jp_fenwick_example examples/main.cpp)
target_link_libraries(jp_fenwick_example PRIVATE olj_jp_fenwick)

option(OLJ_JP_FENWICK_BUILD_TESTS "Build jp_fenwick tests" ON)

if(OLJ_JP_FENWICK_BUILD_TESTS)
    enable_testing()

    add_executable(jp_fenwick_test tests/test_jp_fenwick.cpp)
    target_link_libraries(jp_fenwick_test PRIVATE olj_jp_fenwick)

    add_test(NAME jp_fenwick_test COMMAND jp_fenwick_test)
endif()
