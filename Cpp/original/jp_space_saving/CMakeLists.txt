cmake_minimum_required(VERSION 3.16)

project(olj_jp_space_saving LANGUAGES CXX)

add_library(olj_jp_space_saving INTERFACE)

target_include_directories(
    olj_jp_space_saving
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_features(olj_jp_space_saving INTERFACE cxx_std_17)

add_executable(jp_space_saving_example examples/main.cpp)
target_link_libraries(jp_space_saving_example PRIVATE olj_jp_space_saving)

option(OLJ_JP_SPACE_SAVING_BUILD_TESTS "Build jp_space_saving tests" ON)

if(OLJ_JP_SPACE_SAVING_BUILD_TESTS)
    enable_testing()

    add_executable(jp_space_saving_test tests/test_jp_space_saving.cpp)
    target_link_libraries(jp_space_saving_test PRIVATE olj_jp_space_saving)

    add_test(NAME jp_space_saving_test COMMAND jp_space_saving_test)
endif()
