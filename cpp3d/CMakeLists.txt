cmake_minimum_required(VERSION 3.24)
project(fourth_wing_cpp3d_staircase LANGUAGES C CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

include(FetchContent)
set(BUILD_EXAMPLES OFF CACHE BOOL "" FORCE)
set(BUILD_GAMES OFF CACHE BOOL "" FORCE)
set(BUILD_SHARED_LIBS OFF CACHE BOOL "" FORCE)
FetchContent_Declare(
  raylib
  GIT_REPOSITORY https://github.com/raysan5/raylib.git
  GIT_TAG 5.5
  GIT_SHALLOW TRUE
)
FetchContent_MakeAvailable(raylib)

add_executable(staircase_proof src/staircase_proof.cpp)
target_link_libraries(staircase_proof PRIVATE raylib)

add_executable(visual_assets src/visual_assets.cpp)
target_link_libraries(visual_assets PRIVATE raylib)
target_compile_definitions(staircase_proof PRIVATE
  RAYLIB_VERSION_MAJOR=5
  RAYLIB_VERSION_MINOR=5
)
if(MSVC)
  target_compile_options(staircase_proof PRIVATE /W4 /permissive-)
else()
  target_compile_options(staircase_proof PRIVATE -Wall -Wextra -Wpedantic)
endif()
