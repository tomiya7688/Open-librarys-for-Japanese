cmake_minimum_required(VERSION 3.16)

project(olj_jp_ring_buffer LANGUAGES CXX)

add_library(olj_jp_ring_buffer INTERFACE)

target_include_directories(
    olj_jp_ring_buffer
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_jp_ring_buffer INTERFACE cxx_std_17)

add_executable(jp_ring_buffer_example examples/main.cpp)
target_link_libraries(jp_ring_buffer_example PRIVATE olj_jp_ring_buffer)

option(OLJ_JP_RING_BUFFER_BUILD_TESTS "Build jp_ring_buffer tests" ON)

if(OLJ_JP_RING_BUFFER_BUILD_TESTS)
    enable_testing()

    add_executable(jp_ring_buffer_test tests/test_jp_ring_buffer.cpp)
    target_link_libraries(jp_ring_buffer_test PRIVATE olj_jp_ring_buffer)

    add_test(NAME jp_ring_buffer_test COMMAND jp_ring_buffer_test)
endif()
