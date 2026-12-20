cmake_minimum_required(VERSION 3.16)

project(olj_jp_manuscript LANGUAGES CXX)

add_library(olj_jp_manuscript INTERFACE)

target_include_directories(
    olj_jp_manuscript
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_jp_manuscript INTERFACE cxx_std_17)

add_executable(jp_manuscript_example examples/main.cpp)
target_link_libraries(jp_manuscript_example PRIVATE olj_jp_manuscript)

option(OLJ_JP_MANUSCRIPT_BUILD_TESTS "Build jp_manuscript tests" ON)

if(OLJ_JP_MANUSCRIPT_BUILD_TESTS)
    enable_testing()

    add_executable(jp_manuscript_test tests/test_jp_manuscript.cpp)
    target_link_libraries(jp_manuscript_test PRIVATE olj_jp_manuscript)

    add_test(NAME jp_manuscript_test COMMAND jp_manuscript_test)
endif()
