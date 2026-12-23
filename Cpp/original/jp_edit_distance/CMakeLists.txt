cmake_minimum_required(VERSION 3.16)

project(olj_jp_edit_distance LANGUAGES CXX)

add_library(olj_jp_edit_distance INTERFACE)

target_include_directories(
    olj_jp_edit_distance
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_jp_edit_distance INTERFACE cxx_std_17)

add_executable(jp_edit_distance_example examples/main.cpp)
target_link_libraries(jp_edit_distance_example PRIVATE olj_jp_edit_distance)

option(OLJ_JP_EDIT_DISTANCE_BUILD_TESTS "Build jp_edit_distance tests" ON)

if(OLJ_JP_EDIT_DISTANCE_BUILD_TESTS)
    enable_testing()

    add_executable(jp_edit_distance_test tests/test_jp_edit_distance.cpp)
    target_link_libraries(jp_edit_distance_test PRIVATE olj_jp_edit_distance)

    add_test(NAME jp_edit_distance_test COMMAND jp_edit_distance_test)
endif()
