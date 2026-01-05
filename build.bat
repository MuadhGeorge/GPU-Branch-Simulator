@echo off
REM Build script for WarpTrace (Windows)

echo ================================
echo WarpTrace Build Script
echo ================================
echo.

REM Create build directory
if not exist build (
    echo Creating build directory...
    mkdir build
)

cd build

REM Configure
echo Configuring with CMake...
cmake ..

REM Build
echo.
echo Building...
cmake --build . --config Release

echo.
echo ================================
echo Build complete!
echo ================================
echo.
echo Executable: build\Release\warptrace.exe (or build\warptrace.exe)
echo.
echo To run the demo:
echo   .\build\Release\warptrace.exe --demo
echo.
echo To analyze SASS code:
echo   cd src\python
echo   python main.py sample
echo   python main.py analyze sample.sass
echo   cd ..\..
echo   .\build\Release\warptrace.exe sample.json

cd ..

