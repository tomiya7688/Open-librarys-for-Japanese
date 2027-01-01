cmake_minimum_required(VERSION 3.16)

project(olj_jp_geohash LANGUAGES CXX)

add_library(olj_jp_geohash INTERFACE)

target_include_directories(
    olj_jp_geohash
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_jp_geohash INTERFACE cxx_std_17)

add_executable(jp_geohash_example examples/main.cpp)
target_link_libraries(jp_geohash_example PRIVATE olj_jp_geohash)

option(OLJ_JP_GEOHASH_BUILD_TESTS "Build jp_geohash tests" ON)

if(OLJ_JP_GEOHASH_BUILD_TESTS)
    enable_testing()

    add_executable(jp_geohash_test tests/test_jp_geohash.cpp)
    target_link_libraries(jp_geohash_test PRIVATE olj_jp_geohash)

    add_test(NAME jp_geohash_test COMMAND jp_geohash_test)
endif()
