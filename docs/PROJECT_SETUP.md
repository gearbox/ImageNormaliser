# ImageNormaliser - Project Setup Documentation

## 📁 Project Structure Created

```
ImageNormaliser/
├── src/
│   └── imagenormaliser/          # Main package
│       ├── __init__.py            # Package initialization with version
│       ├── py.typed               # Type hints marker
│       ├── core/                  # Core business logic
│       │   └── __init__.py
│       ├── services/              # Service layer (DI)
│       │   └── __init__.py
│       ├── utils/                 # Utilities
│       │   └── __init__.py
│       └── config/                # Configuration
│           └── __init__.py
├── tests/                         # Test suite
│   └── __init__.py
├── docs/                          # Documentation
├── pyproject.toml                 # Project configuration
├── .env.example                   # Environment variables template
├── .gitignore                     # Git ignore rules
├── .pre-commit-config.yaml        # Pre-commit hooks
├── .python-version                # Python version (from UV)
├── README.md                      # Project documentation
├── CONTRIBUTING.md                # Contribution guidelines
└── LICENSE                        # MIT License
```

## 🔧 Configuration Details

### pyproject.toml

The `pyproject.toml` file has been configured with:

#### Core Dependencies
- **iopaint** (>=1.3.0) - Advanced inpainting library
- **pillow** (>=10.0.0) - Image processing
- **opencv-python** (>=4.8.0) - Computer vision
- **numpy** (>=1.24.0) - Numerical computing
- **torch** (>=2.0.0) - Deep learning framework
- **torchvision** (>=0.15.0) - Vision models
- **pydantic** (>=2.0.0) - Data validation
- **pydantic-settings** (>=2.0.0) - Settings management
- **dependency-injector** (>=4.41.0) - Dependency injection
- **loguru** (>=0.7.0) - Logging
- **python-dotenv** (>=1.0.0) - Environment variables
- **typer** (>=0.9.0) - CLI framework
- **rich** (>=13.0.0) - Terminal formatting

#### Dev Dependencies
- **pytest** - Testing framework
- **pytest-cov** - Coverage reporting
- **pytest-asyncio** - Async test support
- **pytest-mock** - Mocking
- **black** - Code formatting
- **ruff** - Fast linting
- **mypy** - Static type checking
- **pre-commit** - Git hooks

#### Code Quality Tools Configured
- **Ruff**: Line length 100, Python 3.11+ target
- **Black**: Line length 100, Python 3.11+ target
- **MyPy**: Strict mode enabled
- **Pytest**: Coverage and test configuration

## 🚀 Getting Started

### 1. Install Dependencies

```bash
cd ImageNormaliser

# Install all dependencies
uv sync

# Install with dev dependencies
uv sync --all-extras
```

### 2. Setup Environment

```bash
# Copy example environment file
cp .env.example .env

# Edit .env with your settings
nano .env
```

### 3. Install Pre-commit Hooks

```bash
uv run pre-commit install
```

### 4. Verify Installation

```bash
# Run tests
uv run pytest

# Check code quality
uv run black src/ tests/ --check
uv run ruff check src/ tests/
uv run mypy src/
```

## 📝 Next Steps: Implementation Plan

### Phase 1: Configuration Layer

Create `src/imagenormaliser/config/settings.py`:
```python
from pydantic_settings import BaseSettings
from pathlib import Path

class Settings(BaseSettings):
    # Logging
    log_level: str = "INFO"
    log_format: str = "json"

    # Image Processing
    default_width: int = 1024
    default_height: int = 768
    max_image_size: int = 4096
    maintain_aspect_ratio: bool = True

    # IOPaint
    inpaint_model: str = "lama"
    inpaint_device: str = "cuda"
    inpaint_hd_strategy: str = "resize"

    # Performance
    batch_size: int = 1
    num_workers: int = 4
    enable_xformers: bool = False

    # Output
    output_quality: int = 95
    output_format: str = "png"

    class Config:
        env_file = ".env"
        case_sensitive = False
```

### Phase 2: Utilities Layer

Create `src/imagenormaliser/utils/image_utils.py`:
- Image loading/saving
- Resolution calculations
- Aspect ratio preservation
- Format conversions

Create `src/imagenormaliser/utils/validators.py`:
- Input validation
- Path validation
- Parameter validation

### Phase 3: Core Business Logic

Create `src/imagenormaliser/core/normalizer.py`:
- Resolution normalization logic
- Aspect ratio handling
- Image preprocessing

Create `src/imagenormaliser/core/cleaner.py`:
- Text detection
- Mask generation
- Inpainting integration

### Phase 4: Service Layer

Create `src/imagenormaliser/services/image_service.py`:
- High-level API
- Dependency injection container
- Orchestration logic

### Phase 5: CLI

Create `src/imagenormaliser/cli.py`:
- Typer-based CLI
- Rich output formatting
- Progress indicators

### Phase 6: Testing

Create comprehensive tests:
- `tests/test_config.py`
- `tests/test_utils.py`
- `tests/test_normalizer.py`
- `tests/test_cleaner.py`
- `tests/test_service.py`
- `tests/test_cli.py`

## 🏗️ Architecture Principles Applied

### SOLID Principles

1. **Single Responsibility**: Each class has one reason to change
   - `Normalizer` - handles resolution
   - `Cleaner` - handles text removal
   - `ImageService` - orchestrates operations

2. **Open/Closed**: Open for extension, closed for modification
   - Strategy pattern for different inpainting models
   - Plugin system for custom processors

3. **Liskov Substitution**: Interfaces can be substituted
   - Abstract base classes for processors
   - Consistent interfaces across implementations

4. **Interface Segregation**: Clients don't depend on unused interfaces
   - Separate interfaces for different operations
   - Minimal interface contracts

5. **Dependency Inversion**: Depend on abstractions
   - Dependency injection throughout
   - Configuration-driven behavior

### DRY (Don't Repeat Yourself)

- Shared utilities in `utils/`
- Configuration centralized in `config/`
- Common test fixtures

### KISS (Keep It Simple, Stupid)

- Clear module boundaries
- Simple, focused functions
- Minimal complexity per component

## 🔐 Security & Best Practices

- Environment variables for sensitive config
- Type hints for runtime safety
- Comprehensive error handling
- Logging throughout
- Input validation

## 📊 Performance Considerations

- GPU acceleration support
- Batch processing capability
- Lazy loading of models
- Efficient numpy operations
- Configurable worker threads

## 🧪 Testing Strategy

- Unit tests for core logic
- Integration tests for services
- Mocking external dependencies
- Coverage target: >80%
- Performance benchmarks

## 📚 Documentation

- Docstrings for all public APIs
- Type hints for clarity
- README with examples
- Contributing guidelines
- Architecture documentation

## 🎯 Development Workflow

1. Create feature branch
2. Write tests first (TDD)
3. Implement feature
4. Run quality checks
5. Submit PR

## 🔄 CI/CD Readiness

The project is set up for:
- GitHub Actions
- Pre-commit hooks
- Automated testing
- Code quality checks
- Coverage reporting

## 📦 Distribution

Ready for:
- PyPI publication
- Docker containerization
- Package distribution

## 🤝 Contribution

See `CONTRIBUTING.md` for:
- Development setup
- Code standards
- Testing requirements
- PR process

## 📄 License

MIT License - see `LICENSE` file

---

**Ready to code!** The project structure follows best practices and is ready for implementation.
