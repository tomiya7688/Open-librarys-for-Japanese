cmake_minimum_required(VERSION 3.16)

project(olj_jp_hyperloglog LANGUAGES CXX)

add_library(olj_jp_hyperloglog INTERFACE)

target_include_directories(
    olj_jp_hyperloglog
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_jp_hyperloglog INTERFACE cxx_std_17)

add_executable(jp_hyperloglog_example examples/main.cpp)
target_link_libraries(jp_hyperloglog_example PRIVATE olj_jp_hyperloglog)

option(OLJ_JP_HYPERLOGLOG_BUILD_TESTS "Build jp_hyperloglog tests" ON)

if(OLJ_JP_HYPERLOGLOG_BUILD_TESTS)
    enable_testing()

    add_executable(jp_hyperloglog_test tests/test_jp_hyperloglog.cpp)
    target_link_libraries(jp_hyperloglog_test PRIVATE olj_jp_hyperloglog)

    add_test(NAME jp_hyperloglog_test COMMAND jp_hyperloglog_test)
endif()
