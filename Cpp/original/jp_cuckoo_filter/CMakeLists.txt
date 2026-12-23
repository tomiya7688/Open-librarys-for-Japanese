cmake_minimum_required(VERSION 3.16)

project(olj_jp_cuckoo_filter LANGUAGES CXX)

add_library(olj_jp_cuckoo_filter INTERFACE)

target_include_directories(
    olj_jp_cuckoo_filter
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_jp_cuckoo_filter INTERFACE cxx_std_17)

add_executable(jp_cuckoo_filter_example examples/main.cpp)
target_link_libraries(jp_cuckoo_filter_example PRIVATE olj_jp_cuckoo_filter)

option(OLJ_JP_CUCKOO_FILTER_BUILD_TESTS "Build jp_cuckoo_filter tests" ON)

if(OLJ_JP_CUCKOO_FILTER_BUILD_TESTS)
    enable_testing()

    add_executable(jp_cuckoo_filter_test tests/test_jp_cuckoo_filter.cpp)
    target_link_libraries(jp_cuckoo_filter_test PRIVATE olj_jp_cuckoo_filter)

    add_test(NAME jp_cuckoo_filter_test COMMAND jp_cuckoo_filter_test)
endif()
