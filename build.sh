#!/bin/bash
# Build script for WarpTrace (Linux/Mac)

set -e

echo "================================"
echo "WarpTrace Build Script"
echo "================================"
echo ""

# Create build directory
if [ ! -d "build" ]; then
    echo "Creating build directory..."
    mkdir build
fi

cd build

# Configure
echo "Configuring with CMake..."
cmake ..

# Build
echo ""
echo "Building..."
cmake --build . --config Release

echo ""
echo "================================"
echo "Build complete!"
echo "================================"
echo ""
echo "Executable: build/warptrace"
echo ""
echo "To run the demo:"
echo "  ./build/warptrace --demo"
echo ""
echo "To analyze SASS code:"
echo "  cd src/python"
echo "  python main.py sample"
echo "  python main.py analyze sample.sass"
echo "  cd ../.."
echo "  ./build/warptrace sample.json"

