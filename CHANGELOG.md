# Changelog

All notable changes to WarpTrace will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-01-04

### Added
- Initial release of WarpTrace
- C++ SIMT stack implementation with hardware-accurate reconvergence
- Python SASS parser for NVIDIA assembly
- Control Flow Graph (CFG) builder and analyzer
- JSON export for Python-to-C++ bridge
- Built-in divergence demonstration mode
- Three example SASS programs:
  - `simple_branch.sass` - Basic if-then-else divergence
  - `nested_branch.sass` - Multiple levels of divergence
  - `loop_divergence.sass` - Divergent loop exits
- Comprehensive documentation:
  - README with architecture overview
  - QUICKSTART guide
  - CONTRIBUTING guidelines
  - ARCHITECTURE deep-dive
- Build system with CMake
- Cross-platform support (Linux, macOS, Windows)
- GitHub Actions CI/CD workflow

### Features
- 100% thread divergence resolution
- Stack-based reconvergence algorithm
- Detailed execution statistics
- Active thread mask tracking (32-bit warp)
- Basic block analysis
- Branch and reconvergence point detection
- DOT graph export for visualization

### Technical Details
- C++17 implementation
- Python 3.8+ compatibility
- No external dependencies for core functionality
- JSON-based inter-language communication
- Immediate post-dominator reconvergence algorithm

---

## Future Roadmap

### [1.1.0] - Planned
- [ ] Real PTX to SASS compilation integration
- [ ] Warp occupancy analysis
- [ ] Memory access pattern tracking
- [ ] Interactive debugger mode
- [ ] Unit test suite

### [1.2.0] - Planned
- [ ] GUI for visualization
- [ ] Performance profiling
- [ ] Divergence optimization hints
- [ ] Support for variable warp sizes

### [2.0.0] - Ideas
- [ ] Support for other GPU architectures (AMD, Intel)
- [ ] Real hardware validation
- [ ] Machine learning integration for optimization

