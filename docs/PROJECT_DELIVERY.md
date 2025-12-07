# ImageNormaliser Project - Complete Setup ✅

## 🎯 Project Specifications

- **Python Version**: 3.10 (compatible with 3.11, 3.12)
- **IOPaint Version**: 1.6.0+
- **Target Platform**: macOS x86 (Intel Core i7, Intel HD Graphics 630, 16GB RAM)
- **Architecture**: SOLID, DRY, KISS principles with Dependency Injection
- **Package Manager**: UV

## 📦 What's Included

### 🔧 Configuration Files
- ✅ **pyproject.toml** - Complete project config with Python 3.10 + IOPaint 1.6.0+ dependencies
- ✅ **.env.example** - Environment variables template optimized for Intel Mac
- ✅ **.gitignore** - Comprehensive ignore rules
- ✅ **.python-version** - Python 3.10
- ✅ **.pre-commit-config.yaml** - Pre-commit hooks (Black, Ruff, MyPy for Python 3.10)

### 📚 Documentation
- ✅ **README.md** - Project overview and features
- ✅ **QUICKSTART.md** - Quick start guide with Mac-specific instructions
- ✅ **PROJECT_SETUP.md** - Detailed architecture and implementation roadmap
- ✅ **DEPENDENCIES.md** - Complete dependency compatibility guide
- ✅ **LICENSE** - MIT License

### 🐍 Source Code Structure
```
src/imagenormaliser/
├── __init__.py              # Package initialization
├── py.typed                 # Type hints marker
├── config/__init__.py       # Configuration layer (to implement)
├── core/__init__.py         # Business logic (to implement)
├── services/__init__.py     # Service layer with DI (to implement)
└── utils/__init__.py        # Utilities (to implement)
```

### 🧪 Test Structure
```
tests/
└── __init__.py              # Test suite (to implement)
```

## 🔑 Key Features

### 1. **Python 3.10 Compatible Dependencies**
All dependencies are carefully selected and version-constrained for Python 3.10:

```toml
# Core dependencies
iopaint>=1.6.0                      # Latest stable
pillow>=9.5.0,<11.0.0              # Python 3.10 compatible
opencv-python>=4.7.0,<5.0.0        # Stable range
numpy>=1.23.0,<2.0.0               # ⚠️ Locked to 1.x (numpy 2.x incompatible)
torch>=2.0.0,<2.5.0                # Compatible with IOPaint 1.6.0
torchvision>=0.15.0,<0.20.0        # Matching torch version
```

### 2. **Mac x86 Optimizations**
- CPU-only PyTorch recommendation (no CUDA bloat)
- Memory-efficient settings for 16GB RAM
- Intel HD Graphics 630 compatibility notes
- Performance tuning guidelines

### 3. **Version Constraints**
All dependencies have **upper bounds** to prevent breaking changes:
- Prevents automatic updates to incompatible major versions
- Ensures reproducible builds
- Critical for NumPy (locked to <2.0.0 as IOPaint doesn't support NumPy 2.x)

### 4. **Code Quality Tools**
- **Black**: Code formatter (line length 100, target py310)
- **Ruff**: Fast linter (target py310)
- **MyPy**: Type checker (strict mode, Python 3.10)
- **Pre-commit**: Automated checks before commits
- **Pytest**: Testing framework with coverage

### 5. **Clean Architecture**
- Separation of concerns (core, services, utils, config)
- Dependency injection ready
- Type hints throughout
- SOLID principles applied

## 🚀 Quick Start

```bash
# 1. Navigate to project
cd ImageNormaliser

# 2. Install dependencies
uv sync --all-extras

# 3. Setup environment (Mac Intel)
cp .env.example .env
# Edit .env: set INPAINT_DEVICE=cpu

# 4. Install pre-commit hooks
uv run pre-commit install

# 5. Verify installation
python --version  # Should be 3.10.x
python -c "import iopaint; print(iopaint.__version__)"  # Should be 1.6.0+
python -c "import numpy; print(numpy.__version__)"      # Should be 1.x.x (NOT 2.x)

# 6. Run checks
uv run black src/ tests/ --check
uv run ruff check src/ tests/
uv run mypy src/
```

## 📋 Next Steps: Implementation

The project structure is ready. Now implement the core functionality:

### Phase 1: Configuration (config/)
- Create `settings.py` with Pydantic settings
- Environment variable loading
- Validation

### Phase 2: Utilities (utils/)
- `image_utils.py` - Image loading/saving, conversions
- `validators.py` - Input validation

### Phase 3: Core Logic (core/)
- `normalizer.py` - Resolution normalization
- `cleaner.py` - Text removal with IOPaint

### Phase 4: Services (services/)
- `image_service.py` - High-level API with DI

### Phase 5: CLI
- `cli.py` - Typer-based command-line interface

### Phase 6: Tests
- Unit tests for all components
- Integration tests
- Fixtures and mocks

See **PROJECT_SETUP.md** for detailed implementation roadmap.

## ⚠️ Important Notes

### NumPy 2.x Incompatibility
**CRITICAL**: IOPaint 1.6.0 does **NOT** support NumPy 2.x. The project locks NumPy to `<2.0.0`.

If you encounter NumPy 2.x:
```bash
uv pip install "numpy>=1.23.0,<2.0.0" --force-reinstall
```

### Mac Intel GPU Limitations
- Intel HD Graphics 630 is **NOT** CUDA-compatible
- No MPS (Metal Performance Shaders) on Intel Macs
- **Use CPU mode**: Set `INPAINT_DEVICE=cpu` in `.env`

### Memory Management (16GB RAM)
- Reserve ~8GB for system
- IOPaint models use 2-8GB depending on model
- Use lightweight models: `lama`, `ldm`, `cv2`
- Set `BATCH_SIZE=1` and `NUM_WORKERS=2`

### PyTorch Installation
For Intel Macs, install CPU-only PyTorch to save space:
```bash
uv pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
```

## 📖 Documentation Quick Links

| Document | Purpose |
|----------|---------|
| **README.md** | Project overview, features, basic usage |
| **QUICKSTART.md** | Fast setup, common commands, Mac tips |
| **DEPENDENCIES.md** | Complete dependency compatibility guide |
| **PROJECT_SETUP.md** | Architecture, implementation roadmap |

## 🔍 Verification Checklist

Before starting development, verify:

- [ ] Python 3.10.x installed: `python --version`
- [ ] UV installed and working: `uv --version`
- [ ] Dependencies installed: `uv sync --all-extras`
- [ ] IOPaint 1.6.0+: `python -c "import iopaint; print(iopaint.__version__)"`
- [ ] NumPy 1.x (not 2.x): `python -c "import numpy; print(numpy.__version__)"`
- [ ] PyTorch installed: `python -c "import torch; print(torch.__version__)"`
- [ ] Pre-commit hooks: `uv run pre-commit install`
- [ ] Code quality checks pass: `uv run black --check src/` etc.
- [ ] Environment configured: `.env` file created with `INPAINT_DEVICE=cpu`
