cmake_minimum_required(VERSION 3.16)

project(olj_jp_fnv1a LANGUAGES CXX)

add_library(olj_jp_fnv1a INTERFACE)

target_include_directories(
    olj_jp_fnv1a
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_jp_fnv1a INTERFACE cxx_std_17)

add_executable(jp_fnv1a_example examples/main.cpp)
target_link_libraries(jp_fnv1a_example PRIVATE olj_jp_fnv1a)

option(OLJ_JP_FNV1A_BUILD_TESTS "Build jp_fnv1a tests" ON)

if(OLJ_JP_FNV1A_BUILD_TESTS)
    enable_testing()

    add_executable(jp_fnv1a_test tests/test_jp_fnv1a.cpp)
    target_link_libraries(jp_fnv1a_test PRIVATE olj_jp_fnv1a)

    add_test(NAME jp_fnv1a_test COMMAND jp_fnv1a_test)
endif()
