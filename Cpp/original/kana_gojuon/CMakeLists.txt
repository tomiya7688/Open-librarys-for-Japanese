cmake_minimum_required(VERSION 3.16)

project(olj_kana_gojuon LANGUAGES CXX)

add_library(olj_kana_gojuon INTERFACE)

target_include_directories(
    olj_kana_gojuon
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_kana_gojuon INTERFACE cxx_std_17)

add_executable(kana_gojuon_example examples/main.cpp)
target_link_libraries(kana_gojuon_example PRIVATE olj_kana_gojuon)

option(OLJ_KANA_GOJUON_BUILD_TESTS "Build kana_gojuon tests" ON)

if(OLJ_KANA_GOJUON_BUILD_TESTS)
    enable_testing()

    add_executable(kana_gojuon_test tests/test_kana_gojuon.cpp)
    target_link_libraries(kana_gojuon_test PRIVATE olj_kana_gojuon)

    add_test(NAME kana_gojuon_test COMMAND kana_gojuon_test)
endif()
