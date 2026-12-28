cmake_minimum_required(VERSION 3.14)
project(piddy VERSION 0.1.0 LANGUAGES C)

add_library(piddy STATIC src/piddy.c)
target_include_directories(piddy PUBLIC ${CMAKE_CURRENT_SOURCE_DIR}/src)
set_target_properties(piddy PROPERTIES C_STANDARD 99 C_STANDARD_REQUIRED ON)
