# Dependency Compatibility Guide

## Project Stack

- **Python**: 3.10, 3.11, 3.12 (primary target: 3.10)
- **IOPaint**: 1.6.0+
- **Target Platform**: macOS x86 (Intel), Core i7, Intel HD Graphics 630, 16GB RAM

## Core Dependencies

### Image Processing & AI

| Package | Version | Notes |
|---------|---------|-------|
| iopaint | >=1.6.0 | Latest stable version with improvements over 1.3.0 |
| torch | >=2.0.0,<=2.2.2 | **Locked to 2.2.2 for Intel Mac compatibility** |
| torchvision | >=0.15.0,<=0.17.2 | Vision models and transforms (matches torch 2.2.2) |
| numpy | >=1.23.0,<2.0.0 | **Locked to 1.x** - numpy 2.x has breaking changes |
| pillow | >=9.5.0,<11.0.0 | Image I/O and basic processing |
| opencv-python | >=4.7.0,<5.0.0 | Computer vision operations |

### Configuration & DI

| Package | Version | Notes |
|---------|---------|-------|
| pydantic | >=2.0.0,<3.0.0 | Data validation and settings |
| pydantic-settings | >=2.0.0,<3.0.0 | Environment-based settings |
| dependency-injector | >=4.41.0,<5.0.0 | Dependency injection container |

### Utilities

| Package | Version | Notes |
|---------|---------|-------|
| loguru | >=0.6.0,<1.0.0 | Simple logging with Python 3.10+ support |
| python-dotenv | >=1.0.0,<2.0.0 | .env file support |
| typer[all] | >=0.9.0,<1.0.0 | CLI framework with all extras |
| rich | >=13.0.0,<14.0.0 | Terminal formatting and progress |

## Development Dependencies

### Testing

| Package | Version | Notes |
|---------|---------|-------|
| pytest | >=7.4.0,<9.0.0 | Test framework |
| pytest-cov | >=4.1.0,<6.0.0 | Coverage plugin |
| pytest-asyncio | >=0.21.0,<1.0.0 | Async test support |
| pytest-mock | >=3.11.0,<4.0.0 | Mocking utilities |

### Code Quality

| Package | Version | Notes |
|---------|---------|-------|
| black | >=23.7.0,<25.0.0 | Code formatter |
| ruff | >=0.1.0,<1.0.0 | Fast linter (replaces flake8, isort, etc.) |
| mypy | >=1.4.0,<2.0.0 | Static type checker |
| pre-commit | >=3.3.0,<4.0.0 | Git hooks manager |

### Documentation

| Package | Version | Notes |
|---------|---------|-------|
| mkdocs | >=1.5.0,<2.0.0 | Documentation generator |
| mkdocs-material | >=9.1.0,<10.0.0 | Material theme |
| mkdocstrings[python] | >=0.22.0,<1.0.0 | Python docstring extraction |

## Version Constraints Explained

### Upper Bounds (Why <X.0.0)

We use upper bounds to prevent automatic updates to major versions that may introduce breaking changes:

- **numpy<2.0.0**: Numpy 2.0 introduces significant API changes
- **torch<2.5.0**: Newer PyTorch versions may have compatibility issues
- **pydantic<3.0.0**: Pydantic v3 will introduce breaking changes
- All others: Standard semantic versioning protection

### Lower Bounds (Why >=X.Y.Z)

- **Python >=3.10**: IOPaint 1.6.0 requires Python 3.10+
- **iopaint >=1.6.0**: Project requirement for latest features
- **torch >=2.0.0**: Required for modern features and performance
- **numpy >=1.23.0**: Compatible with Python 3.10 and Torch 2.0

## IOPaint 1.6.0 Requirements

IOPaint 1.6.0 has the following key dependencies:

```
Python: >=3.10
torch: >=2.0.0
torchvision: >=0.15.0
opencv-python: >=4.7.0
pillow: >=9.0.0
numpy: <2.0.0  # Important: numpy 2.x not supported
```

Our configuration is fully compatible with these requirements.

## Platform-Specific Notes

### macOS x86 (Intel) - Core i7

**Recommended PyTorch Installation:**
```bash
# CPU-only (lightweight, recommended for 16GB RAM)
uv pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu

# With MPS acceleration (if available on macOS 12.3+)
# Note: Intel Macs don't have MPS, so CPU is recommended
uv pip install torch torchvision
```

**Memory Considerations:**
- IOPaint models can use 2-8GB RAM depending on the model
- With 16GB total, leaving 8GB for the system is recommended
- Use `INPAINT_DEVICE=cpu` in `.env` for Intel Macs

**GPU Support:**
- Intel HD Graphics 630 is not CUDA-compatible
- No MPS support on Intel Macs
- CPU inference is the recommended approach

## Testing Dependency Installation

### Verify Installation

```bash
# Check Python version
python --version  # Should be 3.10.x, 3.11.x, or 3.12.x

# Check package versions
uv pip show iopaint
uv pip show torch
uv pip show numpy

# Verify IOPaint
python -c "import iopaint; print(iopaint.__version__)"

# Verify PyTorch
python -c "import torch; print(torch.__version__)"

# Check NumPy version (should be 1.x)
python -c "import numpy; print(numpy.__version__)"
```

### Resolve Conflicts

If you encounter dependency conflicts:

```bash
# Clear UV cache
uv cache clean

# Reinstall with verbose output
uv sync --verbose

# Force reinstall specific package
uv pip install --force-reinstall iopaint
```

## Compatibility Matrix

### Python Versions

| Python | IOPaint 1.6.0 | Torch 2.0+ | NumPy 1.23+ | Status |
|--------|---------------|------------|-------------|--------|
| 3.9 | ❌ | ✅ | ✅ | Not supported |
| 3.10 | ✅ | ✅ | ✅ | **Recommended** |
| 3.11 | ✅ | ✅ | ✅ | Supported |
| 3.12 | ✅ | ✅ | ✅ | Supported |
| 3.13 | ❓ | ❓ | ❓ | Not tested |

### Operating Systems

| OS | CPU | GPU (MPS) | Status |
|----|-----|-----------|--------|
| macOS x86 (Intel) | ✅ | ❌ | Recommended: CPU |
| macOS ARM (M1/M2) | ✅ | ✅ | Can use MPS |
| Linux x86 | ✅ | N/A | CPU or CUDA |
| Windows x86 | ✅ | N/A | CPU or CUDA |

## Upgrade Path

When upgrading dependencies:

1. **Always test in a clean environment**
   ```bash
   uv venv --python 3.10
   source .venv/bin/activate
   uv sync
   ```

2. **Check compatibility**
   - Review IOPaint changelog
   - Check PyTorch compatibility
   - Test with your models

3. **Update incrementally**
   - Don't jump multiple major versions
   - Test after each update
   - Keep CHANGELOG.md updated

## Known Issues & Workarounds

### PyTorch 2.3+ Not Available on Intel Macs
**Issue**: PyTorch stopped building wheels for macOS x86_64 (Intel) after version 2.2.2
**Impact**: Cannot install PyTorch 2.3.0 or newer on Intel Macs
**Workaround**: Project locked to PyTorch 2.2.2 (last Intel Mac version)
**Status**: ✅ Fully functional - PyTorch 2.2.2 has all features needed for this project

Starting from PyTorch 2.3.0 (April 2024), official wheels are only available for:
- Linux x86_64, Linux ARM64
- macOS ARM64 (M1/M2/M3 Macs)
- Windows x86_64
- ❌ macOS x86_64 (Intel Macs) - **No longer supported**

For this project:
- ✅ PyTorch 2.2.2 works perfectly with IOPaint 1.6.0
- ✅ All required features are available
- ✅ No practical limitations
- ℹ️ If you need PyTorch 2.3+, consider using Mac ARM, Linux, or building from source

### NumPy 2.x Incompatibility
**Issue**: IOPaint 1.6.0 is not compatible with NumPy 2.x
**Workaround**: We lock numpy to `<2.0.0` in pyproject.toml

### PyTorch CPU vs GPU
**Issue**: Default PyTorch includes CUDA, increasing package size
**Workaround**: Install CPU-only version for Intel Macs
```bash
uv pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
```

### Memory on 16GB Systems
**Issue**: Large models may cause memory pressure
**Workaround**:
- Use smaller models (lama, ldm)
- Close other applications
- Enable swap if needed

## Support & Updates

For the latest compatibility information:
- IOPaint: https://github.com/Sanster/IOPaint
- PyTorch: https://pytorch.org/
- Check project issues for platform-specific problems
