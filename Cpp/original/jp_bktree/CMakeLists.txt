cmake_minimum_required(VERSION 3.16)

project(olj_jp_bktree LANGUAGES CXX)

add_library(olj_jp_bktree INTERFACE)

target_include_directories(
    olj_jp_bktree
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_jp_bktree INTERFACE cxx_std_17)

add_executable(jp_bktree_example examples/main.cpp)
target_link_libraries(jp_bktree_example PRIVATE olj_jp_bktree)

option(OLJ_JP_BKTREE_BUILD_TESTS "Build jp_bktree tests" ON)

if(OLJ_JP_BKTREE_BUILD_TESTS)
    enable_testing()

    add_executable(jp_bktree_test tests/test_jp_bktree.cpp)
    target_link_libraries(jp_bktree_test PRIVATE olj_jp_bktree)

    add_test(NAME jp_bktree_test COMMAND jp_bktree_test)
endif()
