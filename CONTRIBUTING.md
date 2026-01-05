# Contributing to WarpTrace

Thank you for your interest in contributing to WarpTrace! This document provides guidelines for contributing to the project.

## Ways to Contribute

- 🐛 **Bug Reports**: Found a bug? Open an issue with reproduction steps
- ✨ **Feature Requests**: Have an idea? Discuss it in an issue first
- 📝 **Documentation**: Improve docs, add examples, fix typos
- 💻 **Code**: Submit bug fixes or new features via pull requests

## Development Setup

### Prerequisites

- C++17 compatible compiler (GCC 7+, Clang 5+, MSVC 2017+)
- CMake 3.12+
- Python 3.8+
- Git

### Getting Started

1. **Fork the repository**
   ```bash
   git clone https://github.com/yourusername/warptrace.git
   cd warptrace
   ```

2. **Build the project**
   ```bash
   ./build.sh  # Linux/Mac
   # or
   build.bat   # Windows
   ```

3. **Run tests**
   ```bash
   ./build/warptrace --demo
   ```

## Code Style

### C++

- Use C++17 features where appropriate
- Follow the existing code style (2-space indentation)
- Use meaningful variable and function names
- Add comments for complex logic
- Use `const` and `constexpr` where possible

Example:
```cpp
void SIMTStack::handle_divergence(int taken_pc, int not_taken_pc,
                                  int reconverge_pc, uint32_t taken_mask) {
    // Clear and descriptive implementation
}
```

### Python

- Follow PEP 8 style guidelines
- Use type hints where beneficial
- Write docstrings for public functions
- Keep functions focused and modular

Example:
```python
def parse_instruction(self, line: str, address: int) -> Optional[Instruction]:
    """Parse a single SASS instruction line."""
    # Implementation
```

## Submitting Changes

### Pull Request Process

1. **Create a feature branch**
   ```bash
   git checkout -b feature/my-new-feature
   ```

2. **Make your changes**
   - Write clean, documented code
   - Test your changes thoroughly
   - Update documentation if needed

3. **Commit with clear messages**
   ```bash
   git commit -m "Add support for XYZ feature"
   ```

4. **Push and create PR**
   ```bash
   git push origin feature/my-new-feature
   ```

5. **Describe your changes**
   - What does this PR do?
   - Why is it needed?
   - How has it been tested?

### Commit Message Guidelines

- Use present tense: "Add feature" not "Added feature"
- Be descriptive but concise
- Reference issues: "Fixes #123"

Good examples:
```
Add nested loop divergence support
Fix off-by-one error in stack depth calculation
Update README with installation instructions
```

## Testing

### Manual Testing

1. **Test the demo**
   ```bash
   ./build/warptrace --demo
   ```

2. **Test with examples**
   ```bash
   cd src/python
   python main.py analyze ../../examples/simple_branch.sass
   ```

3. **Test edge cases**
   - Empty input files
   - Malformed SASS
   - Deeply nested branches
   - Large CFGs

### Adding New Examples

When adding SASS examples:

1. Place in `examples/` directory
2. Add descriptive comments
3. Document the divergence pattern
4. Test with both analyzer and simulator

## Documentation

### README Updates

When adding features, update:
- Feature list
- Usage examples
- Command-line options

### Code Documentation

- Add docstrings to new functions
- Comment complex algorithms
- Update header file documentation

## Issue Reporting

### Bug Reports

Include:
- OS and compiler version
- Steps to reproduce
- Expected vs actual behavior
- Relevant error messages

Template:
```markdown
**Environment:**
- OS: Ubuntu 22.04
- Compiler: GCC 11.3
- CMake: 3.22

**Steps to Reproduce:**
1. Run `./build/warptrace test.json`
2. Observe error message

**Expected:** Should execute without errors
**Actual:** Segmentation fault

**Error Output:**
```
[paste error here]
```
```

### Feature Requests

Include:
- Clear description of the feature
- Use case / motivation
- Proposed implementation (optional)

## Architecture

### Adding New SASS Instructions

1. Update `BRANCH_OPS` or `SYNC_OPS` in `sass_parser.py`
2. Add parsing logic if needed
3. Update CFG builder if control flow changes
4. Add test case

### Extending the Simulator

1. Modify `simt_stack.h` for interface changes
2. Implement in `simt_stack.cpp`
3. Update `simulator.cpp` if needed
4. Test thoroughly

## Questions?

- Open a discussion issue
- Check existing documentation
- Review example code

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

Thank you for contributing to WarpTrace! 🚀

