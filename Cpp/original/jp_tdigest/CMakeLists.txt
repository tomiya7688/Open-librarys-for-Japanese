cmake_minimum_required(VERSION 3.16)

project(olj_jp_tdigest LANGUAGES CXX)

add_library(olj_jp_tdigest INTERFACE)

target_include_directories(
    olj_jp_tdigest
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_jp_tdigest INTERFACE cxx_std_17)

add_executable(jp_tdigest_example examples/main.cpp)
target_link_libraries(jp_tdigest_example PRIVATE olj_jp_tdigest)

option(OLJ_JP_TDIGEST_BUILD_TESTS "Build jp_tdigest tests" ON)

if(OLJ_JP_TDIGEST_BUILD_TESTS)
    enable_testing()

    add_executable(jp_tdigest_test tests/test_jp_tdigest.cpp)
    target_link_libraries(jp_tdigest_test PRIVATE olj_jp_tdigest)

    add_test(NAME jp_tdigest_test COMMAND jp_tdigest_test)
endif()
