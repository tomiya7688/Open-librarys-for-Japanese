cmake_minimum_required(VERSION 3.16)

project(olj_jp_fft LANGUAGES CXX)

add_library(olj_jp_fft INTERFACE)

target_include_directories(
    olj_jp_fft
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_jp_fft INTERFACE cxx_std_17)

add_executable(jp_fft_example examples/main.cpp)
target_link_libraries(jp_fft_example PRIVATE olj_jp_fft)

option(OLJ_JP_FFT_BUILD_TESTS "Build jp_fft tests" ON)

if(OLJ_JP_FFT_BUILD_TESTS)
    enable_testing()

    add_executable(jp_fft_test tests/test_jp_fft.cpp)
    target_link_libraries(jp_fft_test PRIVATE olj_jp_fft)

    add_test(NAME jp_fft_test COMMAND jp_fft_test)
endif()
