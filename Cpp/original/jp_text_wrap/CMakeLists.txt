cmake_minimum_required(VERSION 3.16)

project(olj_jp_text_wrap LANGUAGES CXX)

add_library(olj_jp_text_wrap INTERFACE)

target_include_directories(
    olj_jp_text_wrap
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_jp_text_wrap INTERFACE cxx_std_17)

add_executable(jp_text_wrap_example examples/main.cpp)
target_link_libraries(jp_text_wrap_example PRIVATE olj_jp_text_wrap)

option(OLJ_JP_TEXT_WRAP_BUILD_TESTS "Build jp_text_wrap tests" ON)

if(OLJ_JP_TEXT_WRAP_BUILD_TESTS)
    enable_testing()

    add_executable(jp_text_wrap_test tests/test_jp_text_wrap.cpp)
    target_link_libraries(jp_text_wrap_test PRIVATE olj_jp_text_wrap)

    add_test(NAME jp_text_wrap_test COMMAND jp_text_wrap_test)
endif()
