# WarpTrace - Quick Start Guide

Get up and running with WarpTrace in 5 minutes!

## Step 1: Build the C++ Simulator

### On Linux/Mac:
```bash
chmod +x build.sh
./build.sh
```

### On Windows:
```cmd
build.bat
```

Or manually:
```bash
mkdir build && cd build
cmake ..
cmake --build . --config Release
```

## Step 2: Run the Built-in Demo

The easiest way to see WarpTrace in action:

```bash
# Linux/Mac
./build/warptrace --demo

# Windows
.\build\Release\warptrace.exe --demo
```

This runs a built-in simulation showing:
- Branch divergence with 16 threads taking one path, 16 taking another
- Stack-based execution path management
- Automatic reconvergence of all threads

## Step 3: Analyze Real SASS Code

### Create a Sample SASS File

```bash
cd src/python
python main.py sample -o my_kernel.sass
```

This creates `my_kernel.sass` with a simple divergent branch.

### Parse and Generate CFG

```bash
python main.py analyze my_kernel.sass -o my_kernel.json
```

This produces:
- `my_kernel.json` - Control Flow Graph for the simulator
- Console output with CFG statistics

### Run the Simulation

```bash
cd ../..
./build/warptrace src/python/my_kernel.json
```

## Step 4: Try Example Programs

WarpTrace includes three example SASS programs:

### Simple Branch (Easiest)
```bash
cd src/python
python main.py analyze ../../examples/simple_branch.sass -o simple.json
cd ../..
./build/warptrace src/python/simple.json
```

### Nested Branches (Moderate)
```bash
cd src/python
python main.py analyze ../../examples/nested_branch.sass -o nested.json
cd ../..
./build/warptrace src/python/nested.json
```

### Loop Divergence (Advanced)
```bash
cd src/python
python main.py analyze ../../examples/loop_divergence.sass -o loop.json
cd ../..
./build/warptrace src/python/loop.json
```

## Understanding the Output

### Divergence Event
```
[DIVERGENCE] at PC=1
  Current mask: 0xffffffff      # All 32 threads active
  Taken mask:   0x0000ffff      # Threads 0-15 take branch
  Not-taken:    0xffff0000      # Threads 16-31 don't take branch
  Reconverge at PC=4            # Where they'll meet again
  Stack depth: 2
```

### Reconvergence
```
[RECONVERGE] PC=2 -> 4, mask=0xffff -> 0xffffffff
  Active threads: 32            # All threads reunited!
  Stack depth: 0
```

### Statistics
```
=== Execution Statistics ===
Total instructions executed: 156
Divergent branches: 1
Reconvergences: 1
Reconvergence rate: 100%       # Perfect reconvergence!
============================
```

## Troubleshooting

### CMake not found
**Linux:**
```bash
sudo apt-get install cmake
```

**Mac:**
```bash
brew install cmake
```

**Windows:** Download from https://cmake.org/download/

### Python module errors
Make sure you're in the `src/python` directory when running the analyzer:
```bash
cd src/python
python main.py analyze ../../examples/simple_branch.sass
```

### Build errors on Windows
If using Visual Studio, make sure to run from "Developer Command Prompt" or "Developer PowerShell".

## Next Steps

1. **Read the main README.md** for detailed architecture information
2. **Modify example SASS files** to experiment with different divergence patterns
3. **Write your own SASS code** and analyze it
4. **Explore the C++ code** in `src/cpp/` to understand the SIMT stack implementation

## Common Use Cases

### Analyzing Branch Divergence
Use WarpTrace to understand how your GPU code will behave:
```bash
python main.py analyze your_kernel.sass -v    # Verbose output
```

### Generating Visualizations
Export to DOT format for Graphviz:
```bash
python main.py analyze kernel.sass --dot kernel.dot
dot -Tpng kernel.dot -o kernel.png           # Requires Graphviz
```

### Comparing Algorithms
Compare the divergence characteristics of different implementations:
```bash
python main.py analyze algorithm_v1.sass -o v1.json
python main.py analyze algorithm_v2.sass -o v2.json
./build/warptrace v1.json | grep "Divergent branches"
./build/warptrace v2.json | grep "Divergent branches"
```

## Learn More

- **Full Documentation**: See README.md
- **Examples**: Check out the `examples/` directory
- **Source Code**: Explore `src/cpp/` and `src/python/`

---

Happy simulating! 🚀

