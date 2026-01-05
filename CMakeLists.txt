cmake_minimum_required(VERSION 3.12)
project(WarpTrace VERSION 1.0.0 LANGUAGES CXX)

# Set C++ standard
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

# Add compiler warnings
if(MSVC)
    add_compile_options(/W4)
else()
    add_compile_options(-Wall -Wextra -Wpedantic)
endif()

# Find or download nlohmann/json
include(FetchContent)
FetchContent_Declare(
    json
    URL https://github.com/nlohmann/json/releases/download/v3.11.3/json.tar.xz
)
FetchContent_MakeAvailable(json)

# Source files
set(SIMT_SOURCES
    src/cpp/simt_stack.cpp
    src/cpp/simulator.cpp
)

set(SIMT_HEADERS
    src/cpp/simt_stack.h
)

# Create simulator executable
add_executable(warptrace ${SIMT_SOURCES} ${SIMT_HEADERS})

# Link libraries
target_link_libraries(warptrace PRIVATE nlohmann_json::nlohmann_json)

# Include directories
target_include_directories(warptrace PRIVATE ${CMAKE_SOURCE_DIR}/src/cpp)

# Installation
install(TARGETS warptrace DESTINATION bin)

# Print configuration
message(STATUS "WarpTrace GPU Branch Divergence Simulator")
message(STATUS "  Version: ${PROJECT_VERSION}")
message(STATUS "  C++ Standard: ${CMAKE_CXX_STANDARD}")
message(STATUS "  Build Type: ${CMAKE_BUILD_TYPE}")

