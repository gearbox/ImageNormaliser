# ImageNormaliser

Normalises images resolution and cleans text inscriptions using AI-powered inpainting.

## Features

- 🖼️ **Image Resolution Normalization**: Standardize image sizes while maintaining aspect ratios
- 🧹 **Text Removal**: Clean text inscriptions from images using advanced inpainting techniques
- 🎨 **Multiple Inpainting Models**: Support for various state-of-the-art models via IOPaint
- ⚡ **Performance Optimized**: Efficient processing with GPU acceleration support
- 🏗️ **Clean Architecture**: Built following SOLID principles with dependency injection

## Installation

### Using UV (Recommended)

```bash
# Clone the repository
git clone <repository-url>
cd ImageNormaliser

# Create venv (no more warning!)
uv venv --python 3.10

# Install dependencies
uv sync

# Or install with dev dependencies
uv sync --all-extras

# Or install just dev dependencies
uv sync --group dev
```

### Using pip

```bash
pip install -e .

# Or with dev dependencies
pip install -e ".[dev]"
```

## Usage

### Command Line Interface

```bash
# Basic usage
imagenormaliser process --input image.jpg --output output.jpg

# With custom resolution
imagenormaliser process --input image.jpg --output output.jpg --width 1024 --height 768

# Remove text inscriptions
imagenormaliser clean-text --input image.jpg --output output.jpg
```

### Python API

```python
from imagenormaliser.services import ImageNormalizerService
from imagenormaliser.config import Settings

# Initialize service
settings = Settings()
service = ImageNormalizerService(settings)

# Normalize image
normalized_image = service.normalize_resolution(
    input_path="image.jpg",
    target_width=1024,
    target_height=768
)

# Remove text
cleaned_image = service.remove_text(
    input_path="image.jpg"
)
```

## Project Structure

```
ImageNormaliser/
├── src/
│   └── imagenormaliser/
│       ├── __init__.py
│       ├── cli.py              # Command-line interface
│       ├── core/               # Core business logic
│       │   ├── __init__.py
│       │   ├── normalizer.py   # Resolution normalization
│       │   └── cleaner.py      # Text removal logic
│       ├── services/           # Service layer
│       │   ├── __init__.py
│       │   └── image_service.py
│       ├── utils/              # Utilities
│       │   ├── __init__.py
│       │   ├── image_utils.py
│       │   └── validators.py
│       └── config/             # Configuration
│           ├── __init__.py
│           └── settings.py
├── tests/                      # Test suite
├── docs/                       # Documentation
├── pyproject.toml             # Project configuration
└── README.md
```

## Development

### Setup Development Environment

```bash
# Clone and install
uv sync --all-extras

# Install pre-commit hooks
pre-commit install
```

### Running Tests

```bash
# Run all tests
pytest

# With coverage
pytest --cov=src/imagenormaliser --cov-report=html

# Run specific test file
pytest tests/test_normalizer.py
```

### Code Quality

```bash
# Format code
black src/ tests/

# Lint
ruff check src/ tests/

# Type checking
mypy src/
```

## Configuration

Create a `.env` file in the project root:

```env
# Logging
LOG_LEVEL=INFO

# Image Processing
DEFAULT_WIDTH=1024
DEFAULT_HEIGHT=768
MAX_IMAGE_SIZE=4096

# IOPaint Model
INPAINT_MODEL=lama
DEVICE=cuda  # or cpu
```

## Dependencies

### Core Dependencies
- **iopaint**: Advanced inpainting capabilities
- **pillow**: Image processing
- **opencv-python**: Computer vision operations
- **torch**: Deep learning framework (v2.2.2 for Intel Macs)
- **pydantic**: Data validation and settings management

**Note for Intel Mac users**: PyTorch is locked to version 2.2.2, the last version supporting macOS x86_64. This is fully compatible with IOPaint 1.6.0 and all project features.

### Development Dependencies
- **pytest**: Testing framework
- **black**: Code formatting
- **ruff**: Fast Python linter
- **mypy**: Static type checking

## License

MIT License - see LICENSE file for details

## Acknowledgments

- [IOPaint](https://github.com/Sanster/IOPaint) for the excellent inpainting library
- Community contributors

### Test IOPaint

```shell
iopaint start --model lama --device cpu --port 8080
```
