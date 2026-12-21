cmake_minimum_required(VERSION 3.16)

project(olj_jp_eaw_width LANGUAGES CXX)

add_library(olj_jp_eaw_width INTERFACE)

target_include_directories(
    olj_jp_eaw_width
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_jp_eaw_width INTERFACE cxx_std_17)

add_executable(jp_eaw_width_example examples/main.cpp)
target_link_libraries(jp_eaw_width_example PRIVATE olj_jp_eaw_width)

option(OLJ_JP_EAW_WIDTH_BUILD_TESTS "Build jp_eaw_width tests" ON)

if(OLJ_JP_EAW_WIDTH_BUILD_TESTS)
    enable_testing()

    add_executable(jp_eaw_width_test tests/test_jp_eaw_width.cpp)
    target_link_libraries(jp_eaw_width_test PRIVATE olj_jp_eaw_width)

    add_test(NAME jp_eaw_width_test COMMAND jp_eaw_width_test)
endif()
