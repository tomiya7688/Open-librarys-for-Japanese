cmake_minimum_required(VERSION 3.16)

project(olj_jp_murmur3 LANGUAGES CXX)

add_library(olj_jp_murmur3 INTERFACE)

target_include_directories(
    olj_jp_murmur3
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_jp_murmur3 INTERFACE cxx_std_17)

add_executable(jp_murmur3_example examples/main.cpp)
target_link_libraries(jp_murmur3_example PRIVATE olj_jp_murmur3)

option(OLJ_JP_MURMUR3_BUILD_TESTS "Build jp_murmur3 tests" ON)

if(OLJ_JP_MURMUR3_BUILD_TESTS)
    enable_testing()

    add_executable(jp_murmur3_test tests/test_jp_murmur3.cpp)
    target_link_libraries(jp_murmur3_test PRIVATE olj_jp_murmur3)

    add_test(NAME jp_murmur3_test COMMAND jp_murmur3_test)
endif()
