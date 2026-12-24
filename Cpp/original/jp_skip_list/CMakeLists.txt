cmake_minimum_required(VERSION 3.16)

project(olj_jp_skip_list LANGUAGES CXX)

add_library(olj_jp_skip_list INTERFACE)

target_include_directories(
    olj_jp_skip_list
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_jp_skip_list INTERFACE cxx_std_17)

add_executable(jp_skip_list_example examples/main.cpp)
target_link_libraries(jp_skip_list_example PRIVATE olj_jp_skip_list)

option(OLJ_JP_SKIP_LIST_BUILD_TESTS "Build jp_skip_list tests" ON)

if(OLJ_JP_SKIP_LIST_BUILD_TESTS)
    enable_testing()

    add_executable(jp_skip_list_test tests/test_jp_skip_list.cpp)
    target_link_libraries(jp_skip_list_test PRIVATE olj_jp_skip_list)

    add_test(NAME jp_skip_list_test COMMAND jp_skip_list_test)
endif()
