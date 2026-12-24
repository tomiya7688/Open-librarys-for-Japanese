cmake_minimum_required(VERSION 3.16)

project(olj_jp_elias_gamma LANGUAGES CXX)

add_library(olj_jp_elias_gamma INTERFACE)

target_include_directories(
    olj_jp_elias_gamma
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_jp_elias_gamma INTERFACE cxx_std_17)

add_executable(jp_elias_gamma_example examples/main.cpp)
target_link_libraries(jp_elias_gamma_example PRIVATE olj_jp_elias_gamma)

option(OLJ_JP_ELIAS_GAMMA_BUILD_TESTS "Build jp_elias_gamma tests" ON)

if(OLJ_JP_ELIAS_GAMMA_BUILD_TESTS)
    enable_testing()

    add_executable(jp_elias_gamma_test tests/test_jp_elias_gamma.cpp)
    target_link_libraries(jp_elias_gamma_test PRIVATE olj_jp_elias_gamma)

    add_test(NAME jp_elias_gamma_test COMMAND jp_elias_gamma_test)
endif()
