cmake_minimum_required(VERSION 3.16)

project(olj_jp_huffman LANGUAGES CXX)

add_library(olj_jp_huffman INTERFACE)

target_include_directories(
    olj_jp_huffman
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_jp_huffman INTERFACE cxx_std_17)

add_executable(jp_huffman_example examples/main.cpp)
target_link_libraries(jp_huffman_example PRIVATE olj_jp_huffman)

option(OLJ_JP_HUFFMAN_BUILD_TESTS "Build jp_huffman tests" ON)

if(OLJ_JP_HUFFMAN_BUILD_TESTS)
    enable_testing()

    add_executable(jp_huffman_test tests/test_jp_huffman.cpp)
    target_link_libraries(jp_huffman_test PRIVATE olj_jp_huffman)

    add_test(NAME jp_huffman_test COMMAND jp_huffman_test)
endif()
