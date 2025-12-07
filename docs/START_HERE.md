# 🚀 START HERE - Your First Steps

Welcome to ImageNormaliser! This guide will get you started in **5 minutes**.

## ✅ What You Have

A complete Python 3.10 project with:
- ✅ IOPaint 1.6.0+ configured
- ✅ All dependencies for Mac x86 (Intel)
- ✅ SOLID architecture ready for implementation
- ✅ Comprehensive documentation

## 📋 Prerequisites Check

Before starting, make sure you have:

1. **Python 3.10.x** (or 3.11, 3.12)
   ```bash
   python --version
   # Should show: Python 3.10.x
   ```

2. **UV package manager** installed
   ```bash
   uv --version
   # If not installed:
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```

## 🎯 5-Minute Setup

### Step 1: Navigate to Project (30 seconds)
```bash
cd ImageNormaliser
```

### Step 2: Install Dependencies (2-3 minutes)
```bash
# Install all dependencies
uv sync --all-extras

# For Intel Mac: Install CPU-only PyTorch (saves ~2GB)
uv pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
```

### Step 3: Configure Environment (30 seconds)
```bash
# Copy environment template
cp .env.example .env

# Edit .env file (use nano, vim, or any editor)
nano .env
```

**Required settings for Intel Mac:**
```env
INPAINT_DEVICE=cpu          # ⚠️ Important: Intel HD Graphics 630 needs CPU
INPAINT_MODEL=lama          # Fast and efficient
NUM_WORKERS=2               # For 16GB RAM
```

Save and exit (in nano: Ctrl+X, then Y, then Enter)

### Step 4: Setup Pre-commit Hooks (30 seconds)
```bash
uv run pre-commit install
```

### Step 5: Verify Installation (1 minute)
```bash
# Check Python version
python --version

# Verify IOPaint (should be 1.6.0+)
python -c "import iopaint; print(f'IOPaint: {iopaint.__version__}')"

# Verify NumPy (should be 1.x, NOT 2.x)
python -c "import numpy; print(f'NumPy: {numpy.__version__}')"

# Check PyTorch
python -c "import torch; print(f'PyTorch: {torch.__version__}')"

# Run code quality checks
uv run black src/ --check
uv run ruff check src/
```

✅ **If all checks pass, you're ready to code!**

## 📚 Next: Read the Documentation

### For Quick Start
👉 **QUICKSTART.md** - Common commands, Mac-specific tips

### For Updates Info
👉 **UPDATE_SUMMARY.md** - What changed for Python 3.10 / IOPaint 1.6.0

### For Complete Overview
👉 **PROJECT_DELIVERY.md** - Full project summary

### For Implementation
👉 **PROJECT_SETUP.md** - Architecture and roadmap

### For Dependencies
👉 **DEPENDENCIES.md** - Compatibility guide

## 🏗️ Start Building

### Phase 1: Configuration Layer
Create `src/imagenormaliser/config/settings.py`:
```python
from pydantic_settings import BaseSettings
from pathlib import Path

class Settings(BaseSettings):
    # Logging
    log_level: str = "INFO"

    # IOPaint
    inpaint_model: str = "lama"
    inpaint_device: str = "cpu"

    # Image settings
    default_width: int = 1024
    default_height: int = 768

    class Config:
        env_file = ".env"
        case_sensitive = False
```

### Phase 2: Run Your First Test
```bash
# After implementing settings.py
python -c "from imagenormaliser.config.settings import Settings; s = Settings(); print(s)"
```

## ⚡ Quick Commands Reference

```bash
# Format code
uv run black src/ tests/

# Lint
uv run ruff check src/ tests/ --fix

# Type check
uv run mypy src/

# Run tests (once implemented)
uv run pytest -v

# Run all checks at once
uv run black src/ tests/ && \
uv run ruff check src/ tests/ && \
uv run mypy src/ && \
uv run pytest
```

## 🐛 Common Issues & Quick Fixes

### Issue: NumPy 2.x installed
```bash
python -c "import numpy; print(numpy.__version__)"
# If it shows 2.x:
uv pip install "numpy>=1.23.0,<2.0.0" --force-reinstall
```

### Issue: CUDA errors on Intel Mac
```bash
# Make sure .env has:
INPAINT_DEVICE=cpu
```

### Issue: Memory errors
```bash
# Reduce workers in .env:
NUM_WORKERS=1
BATCH_SIZE=1
```

### Issue: Dependencies conflict
```bash
# Clean and reinstall
uv cache clean
rm -rf .venv
uv sync --all-extras
```

## 📖 Documentation Map

| File | When to Read |
|------|--------------|
| **START_HERE.md** (this file) | 👈 First thing! |
| **QUICKSTART.md** | For quick commands and tips |
| **PROJECT_DELIVERY.md** | For complete overview |
| **UPDATE_SUMMARY.md** | To understand Python 3.10 changes |
| **DEPENDENCIES.md** | For dependency issues |
| **PROJECT_SETUP.md** | When starting implementation |
| **CONTRIBUTING.md** | Before contributing |
| **README.md** | For project overview |

## ✨ You're All Set!

Your ImageNormaliser project is ready with:
- ✅ Python 3.10 + IOPaint 1.6.0+
- ✅ Mac x86 (Intel) optimized
- ✅ Clean architecture (SOLID/DRY/KISS)
- ✅ All tools configured
- ✅ Comprehensive documentation

**Start implementing following the roadmap in PROJECT_SETUP.md!**

---

## 💡 Pro Tips

1. **Always run checks before committing**
   ```bash
   git add .
   git commit -m "Your message"  # Pre-commit will run automatically
   ```

2. **Use CPU-only PyTorch for Intel Mac** (saves space)
   ```bash
   uv pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
   ```

3. **Monitor memory usage** while developing
   ```bash
   top -o MEM
   ```

4. **Choose lightweight models** for your 16GB RAM
   - ✅ `lama` - Fast and efficient (recommended)
   - ✅ `ldm` - Good quality
   - ❌ `sd1.5`, `sdxl` - Too large for 16GB

## 🎉 Happy Coding!

If you have questions, check:
- **QUICKSTART.md** for common commands
- **DEPENDENCIES.md** for compatibility
- **PROJECT_SETUP.md** for architecture

Built with ❤️ for Python 3.10 + IOPaint 1.6.0 on Mac x86
