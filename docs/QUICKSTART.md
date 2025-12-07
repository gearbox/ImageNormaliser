# Quick Start Guide

## 📋 Project Stack
- **Python**: 3.10 (also compatible with 3.11, 3.12)
- **IOPaint**: 1.6.0+
- **Platform**: macOS x86 (Intel Core i7, 16GB RAM)

## 🚀 Installation & Setup

```bash
# Navigate to project
cd ImageNormaliser

# Install dependencies with UV
uv sync --all-extras

# Setup environment
cp .env.example .env

# Install pre-commit hooks
uv run pre-commit install
```

## ✅ Verify Setup

```bash
# Check Python version (should be 3.10.x)
python --version  # Expected: Python 3.10.x, 3.11.x, or 3.12.x

# Verify UV installation
uv --version

# Check IOPaint version (should be 1.6.0+)
python -c "import iopaint; print(f'IOPaint: {iopaint.__version__}')"

# Verify NumPy version (should be 1.x, NOT 2.x)
python -c "import numpy; print(f'NumPy: {numpy.__version__}')"

# Check PyTorch
python -c "import torch; print(f'PyTorch: {torch.__version__}')"

# List installed dependencies
uv pip list

# Run code quality checks
uv run black src/ tests/ --check
uv run ruff check src/ tests/
uv run mypy src/

# Run tests (will pass when tests are implemented)
uv run pytest -v
```

## 📋 Common Commands

### Development

```bash
# Format code
uv run black src/ tests/

# Lint and fix
uv run ruff check src/ tests/ --fix

# Type check
uv run mypy src/

# Run tests with coverage
uv run pytest --cov=src/imagenormaliser --cov-report=html

# Run specific test
uv run pytest tests/test_normalizer.py -v
```

### Package Management

```bash
# Add new dependency
uv add package-name

# Add dev dependency
uv add --dev package-name

# Update dependencies
uv sync

# Show dependency tree
uv pip list --tree
```

### Git Workflow

```bash
# Create feature branch
git checkout -b feature/your-feature

# Stage changes
git add .

# Commit (pre-commit will run automatically)
git commit -m "feat: your feature description"

# Push to remote
git push origin feature/your-feature
```

## 🔧 Environment Variables

Edit `.env` file:

```env
# Required
INPAINT_MODEL=lama
INPAINT_DEVICE=cpu  # Use 'cpu' for Intel Macs (no CUDA support)

# Optional
LOG_LEVEL=INFO
DEFAULT_WIDTH=1024
DEFAULT_HEIGHT=768
OUTPUT_FORMAT=png
```

## 🍎 Mac-Specific Setup (x86 Intel)

### Optimized PyTorch Installation

For Intel Macs, install CPU-only PyTorch to save space (no CUDA support):

```bash
# Option 1: CPU-only (recommended for Intel Macs)
uv pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu

# Option 2: Default installation (includes CUDA, larger)
uv sync  # Will install CUDA-enabled version
```

### Performance Tips

**Hardware**: Intel Core i7, Intel HD Graphics 630, 16GB RAM

1. **Use CPU mode**: Intel HD Graphics 630 doesn't support CUDA
   ```env
   INPAINT_DEVICE=cpu
   ```

2. **Choose lightweight models**:
   ```env
   INPAINT_MODEL=lama  # Recommended: fast and efficient
   # Alternatives: ldm, cv2
   ```

3. **Memory management**:
   ```env
   BATCH_SIZE=1
   NUM_WORKERS=2  # Lower for 16GB RAM
   ```

4. **Close unnecessary apps** when running large inference jobs

## 📦 Dependencies Installed

### Core (IOPaint 1.6.0+ compatible)
- iopaint (>=1.6.0) - Image inpainting with latest features
- pillow (>=9.5.0,<11.0.0) - Image processing
- opencv-python (>=4.7.0,<5.0.0) - Computer vision
- numpy (>=1.23.0,<2.0.0) - **Critical: Locked to 1.x** (numpy 2.x not compatible)
- torch (>=2.0.0,<2.5.0) - Deep learning
- pydantic (>=2.0.0,<3.0.0) - Data validation
- dependency-injector (>=4.41.0,<5.0.0) - DI container

### Dev Tools
- pytest - Testing
- black - Formatting (target: py310)
- ruff - Linting (target: py310)
- mypy - Type checking (target: 3.10)
- pre-commit - Git hooks

## 🏗️ Project Structure

```
src/imagenormaliser/
├── __init__.py          # Package init
├── cli.py               # CLI interface (to implement)
├── config/              # Configuration
│   ├── __init__.py
│   └── settings.py      # (to implement)
├── core/                # Business logic
│   ├── __init__.py
│   ├── normalizer.py    # (to implement)
│   └── cleaner.py       # (to implement)
├── services/            # Service layer
│   ├── __init__.py
│   └── image_service.py # (to implement)
└── utils/               # Utilities
    ├── __init__.py
    ├── image_utils.py   # (to implement)
    └── validators.py    # (to implement)
```

## 💡 Next Implementation Steps

1. **Configuration** (`config/settings.py`)
   - Pydantic settings
   - Environment variable loading
   - Validation

2. **Utilities** (`utils/`)
   - Image loading/saving
   - Resolution calculations
   - Validators

3. **Core Logic** (`core/`)
   - Normalizer class
   - Cleaner class
   - IOPaint integration

4. **Services** (`services/`)
   - ImageService with DI
   - High-level API

5. **CLI** (`cli.py`)
   - Typer commands
   - Rich output

6. **Tests** (`tests/`)
   - Unit tests
   - Integration tests
   - Fixtures

## 🐛 Troubleshooting

### UV Issues
```bash
# Reinstall UV
curl -LsSf https://astral.sh/uv/install.sh | sh

# Clear cache
uv cache clean

# Force reinstall
uv sync --reinstall
```

### NumPy 2.x Conflict (CRITICAL)
If you see errors about NumPy 2.x:
```bash
# Check NumPy version (should be 1.x)
python -c "import numpy; print(numpy.__version__)"

# If it's 2.x, force downgrade
uv pip install "numpy>=1.23.0,<2.0.0" --force-reinstall

# Reinstall IOPaint
uv pip install --force-reinstall iopaint
```

**Why**: IOPaint 1.6.0 is NOT compatible with NumPy 2.x

### Intel Mac GPU Issues
```bash
# Check if CUDA is available (should be False on Intel Macs)
python -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}')"

# Force CPU mode in .env
echo "INPAINT_DEVICE=cpu" >> .env
```

### Memory Issues on 16GB RAM
```bash
# Monitor memory usage
top -o MEM

# Reduce workers in .env
echo "NUM_WORKERS=2" >> .env
echo "BATCH_SIZE=1" >> .env

# Use smaller models
echo "INPAINT_MODEL=lama" >> .env  # Fast and memory-efficient
```

### Pre-commit Issues
```bash
# Update hooks
uv run pre-commit autoupdate

# Run manually
uv run pre-commit run --all-files

# Skip hooks temporarily (not recommended)
git commit --no-verify
```

### Dependency Conflicts
```bash
# View dependency tree
uv pip list --tree

# Force sync
uv sync --force

# Start fresh
rm -rf .venv
uv venv --python 3.10
uv sync --all-extras
```

## 📚 Documentation

- `README.md` - Overview and features
- `CONTRIBUTING.md` - Contribution guidelines
- `PROJECT_SETUP.md` - Detailed setup and architecture
- `LICENSE` - MIT License

## 🎯 Ready to Code!

The project is fully set up with:
✅ UV package manager configured
✅ Dependencies defined in pyproject.toml
✅ Code quality tools configured
✅ Pre-commit hooks ready
✅ Project structure in place
✅ Documentation complete

Start implementing the core functionality following the architecture in `PROJECT_SETUP.md`!
