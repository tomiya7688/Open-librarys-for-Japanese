cmake_minimum_required(VERSION 3.16)

project(olj_jp_rabin_karp LANGUAGES CXX)

add_library(olj_jp_rabin_karp INTERFACE)

target_include_directories(
    olj_jp_rabin_karp
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_jp_rabin_karp INTERFACE cxx_std_17)

add_executable(jp_rabin_karp_example examples/main.cpp)
target_link_libraries(jp_rabin_karp_example PRIVATE olj_jp_rabin_karp)

option(OLJ_JP_RABIN_KARP_BUILD_TESTS "Build jp_rabin_karp tests" ON)

if(OLJ_JP_RABIN_KARP_BUILD_TESTS)
    enable_testing()

    add_executable(jp_rabin_karp_test tests/test_jp_rabin_karp.cpp)
    target_link_libraries(jp_rabin_karp_test PRIVATE olj_jp_rabin_karp)

    add_test(NAME jp_rabin_karp_test COMMAND jp_rabin_karp_test)
endif()
