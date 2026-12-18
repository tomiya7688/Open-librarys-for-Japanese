cmake_minimum_required(VERSION 3.16)

project(olj_width_convert LANGUAGES CXX)

add_library(olj_width_convert INTERFACE)

target_include_directories(
    olj_width_convert
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_width_convert INTERFACE cxx_std_17)

add_executable(width_convert_example examples/main.cpp)
target_link_libraries(width_convert_example PRIVATE olj_width_convert)

option(OLJ_WIDTH_CONVERT_BUILD_TESTS "Build width_convert tests" ON)

if(OLJ_WIDTH_CONVERT_BUILD_TESTS)
    enable_testing()

    add_executable(width_convert_test tests/test_width_convert.cpp)
    target_link_libraries(width_convert_test PRIVATE olj_width_convert)

    add_test(NAME width_convert_test COMMAND width_convert_test)
endif()
