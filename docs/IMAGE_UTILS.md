# Image Utilities Documentation

Comprehensive image manipulation utilities optimized for Intel Mac (x86) with efficient memory usage.

## Features

### ✅ Core Capabilities
- **Image Loading/Saving**: Multiple formats (PNG, JPEG, WEBP, BMP, TIFF)
- **Resolution Calculations**: Smart dimension calculations with aspect ratio preservation
- **Resize Strategies**: FIT, FILL, EXACT, PAD
- **Format Conversions**: Seamless conversion between PIL, OpenCV (BGR), and NumPy
- **Validation**: Comprehensive dimension and format validation
- **Performance**: Optimized for Intel CPU with efficient memory usage

## Quick Start

### Basic Usage

```python
from imagenormaliser.utils import (
    load_image,
    save_image,
    resize_image,
    ResizeStrategy,
)

# Load image (returns PIL Image by default)
img = load_image("photo.jpg")

# Resize with aspect ratio preservation
resized = resize_image(img, (1024, 768), ResizeStrategy.FIT)

# Save with quality settings
save_image(resized, "output.png", quality=95, optimize=True)
```

### As NumPy Array

```python
from imagenormaliser.utils import load_image, save_image

# Load as numpy array for processing
arr = load_image("photo.jpg", as_numpy=True)

# Process with numpy/opencv...
processed = arr * 0.8  # Example: darken image

# Save numpy array
save_image(processed, "darkened.jpg", quality=90)
```

## API Reference

### Enums

#### `ImageFormat`
Supported image formats:
- `PNG` - Lossless, supports transparency
- `JPEG` / `JPG` - Lossy, good for photos
- `WEBP` - Modern format, good compression
- `BMP` - Uncompressed
- `TIFF` - High quality, large files

#### `ResizeStrategy`
Resize behavior:
- `FIT` - Fit within dimensions, preserve aspect ratio (most common)
- `FILL` - Fill dimensions, preserve aspect ratio, may crop
- `EXACT` - Exact dimensions, may distort image
- `PAD` - Fit with padding to exact dimensions

### Core Functions

#### `load_image()`
```python
def load_image(
    path: Union[str, Path],
    *,
    as_numpy: bool = False,
    as_rgb: bool = True,
) -> Union[PILImage, ImageArray]:
    """
    Load an image from file.

    Args:
        path: Path to image file
        as_numpy: Return as numpy array instead of PIL Image
        as_rgb: Convert to RGB color space

    Returns:
        PIL Image or numpy array

    Raises:
        ImageLoadError: If loading fails
        FileNotFoundError: If file doesn't exist
    """
```

**Examples:**
```python
# Load as PIL Image (default)
img = load_image("photo.jpg")

# Load as numpy array for OpenCV
arr = load_image("photo.jpg", as_numpy=True)

# Load and keep original color space
img = load_image("photo.jpg", as_rgb=False)
```

#### `save_image()`
```python
def save_image(
    image: Union[PILImage, ImageArray],
    path: Union[str, Path],
    *,
    quality: int = 95,
    optimize: bool = True,
    format: Optional[ImageFormat] = None,
) -> Path:
    """
    Save an image to file.

    Args:
        image: PIL Image or numpy array
        path: Destination path
        quality: JPEG/WEBP quality (1-100)
        optimize: Enable file size optimization
        format: Force specific format (infers from extension if None)

    Returns:
        Path to saved file

    Raises:
        ImageSaveError: If saving fails
        ValueError: If quality out of range
    """
```

**Examples:**
```python
# Save with high quality
save_image(img, "output.jpg", quality=95)

# Save optimized PNG
save_image(img, "output.png", optimize=True)

# Force format
save_image(img, "output", format=ImageFormat.WEBP)

# Save numpy array
save_image(arr, "output.jpg")
```

### Resolution & Resizing

#### `calculate_resize_dimensions()`
```python
def calculate_resize_dimensions(
    current_size: Tuple[int, int],
    target_size: Tuple[int, int],
    strategy: ResizeStrategy = ResizeStrategy.FIT,
    *,
    max_size: Optional[int] = None,
) -> Tuple[int, int]:
    """
    Calculate new dimensions for resizing.

    Args:
        current_size: Current (width, height)
        target_size: Target (width, height)
        strategy: How to resize
        max_size: Optional maximum dimension

    Returns:
        New (width, height)
    """
```

**Examples:**
```python
from imagenormaliser.utils import calculate_resize_dimensions, ResizeStrategy

# Fit within 1024x768, preserve aspect
new_size = calculate_resize_dimensions(
    (1920, 1080),
    (1024, 768),
    ResizeStrategy.FIT
)
# Returns: (1024, 576)

# Exact dimensions
new_size = calculate_resize_dimensions(
    (1920, 1080),
    (800, 800),
    ResizeStrategy.EXACT
)
# Returns: (800, 800)

# With max size constraint
new_size = calculate_resize_dimensions(
    (2000, 1500),
    (1024, 768),
    ResizeStrategy.FIT,
    max_size=512
)
# Returns: (512, 384)
```

#### `resize_image()`
```python
def resize_image(
    image: Union[PILImage, ImageArray],
    target_size: Tuple[int, int],
    strategy: ResizeStrategy = ResizeStrategy.FIT,
    *,
    max_size: Optional[int] = None,
    interpolation: int = cv2.INTER_LANCZOS4,
) -> Union[PILImage, ImageArray]:
    """
    Resize an image.

    Args:
        image: PIL Image or numpy array
        target_size: Target (width, height)
        strategy: Resize strategy
        max_size: Optional maximum dimension
        interpolation: OpenCV interpolation (for numpy arrays)

    Returns:
        Resized image in same format as input
    """
```

**Interpolation Options:**
- `cv2.INTER_NEAREST` - Fastest, lowest quality
- `cv2.INTER_LINEAR` - Fast, good quality
- `cv2.INTER_CUBIC` - Slower, better quality
- `cv2.INTER_LANCZOS4` - Best quality (default), slowest

**Examples:**
```python
from imagenormaliser.utils import resize_image, ResizeStrategy
import cv2

# Resize PIL Image
resized = resize_image(img, (800, 600), ResizeStrategy.FIT)

# Resize numpy array with different interpolation
resized = resize_image(
    arr,
    (1024, 768),
    ResizeStrategy.FIT,
    interpolation=cv2.INTER_CUBIC
)

# Resize with max constraint
resized = resize_image(
    img,
    (2048, 1536),
    ResizeStrategy.FIT,
    max_size=1024
)
```

### Aspect Ratio

#### `calculate_aspect_ratio()`
```python
def calculate_aspect_ratio(width: int, height: int) -> float:
    """Calculate aspect ratio (width / height)."""
```

**Examples:**
```python
from imagenormaliser.utils import calculate_aspect_ratio

ratio = calculate_aspect_ratio(1920, 1080)  # 1.777... (16:9)
ratio = calculate_aspect_ratio(1024, 768)   # 1.333... (4:3)
```

#### `preserve_aspect_ratio()`
```python
def preserve_aspect_ratio(
    current_size: Tuple[int, int],
    *,
    target_width: Optional[int] = None,
    target_height: Optional[int] = None,
) -> Tuple[int, int]:
    """
    Calculate new dimensions preserving aspect ratio.

    Provide either target_width or target_height (not both).
    """
```

**Examples:**
```python
from imagenormaliser.utils import preserve_aspect_ratio

# Calculate height for target width
new_size = preserve_aspect_ratio((1920, 1080), target_width=1024)
# Returns: (1024, 576)

# Calculate width for target height
new_size = preserve_aspect_ratio((1920, 1080), target_height=720)
# Returns: (1280, 720)
```

### Format Conversions

#### `pil_to_numpy()` / `numpy_to_pil()`
```python
def pil_to_numpy(image: PILImage) -> ImageArray:
    """Convert PIL Image to numpy array (RGB)."""

def numpy_to_pil(array: ImageArray) -> PILImage:
    """Convert numpy array to PIL Image."""
```

**Examples:**
```python
from imagenormaliser.utils import pil_to_numpy, numpy_to_pil

# PIL -> NumPy
arr = pil_to_numpy(img)

# Process with numpy...
processed = arr * 0.8

# NumPy -> PIL
img = numpy_to_pil(processed)
```

#### `pil_to_cv2()` / `cv2_to_pil()`
```python
def pil_to_cv2(image: PILImage) -> ImageArray:
    """Convert PIL Image to OpenCV format (BGR)."""

def cv2_to_pil(array: ImageArray) -> PILImage:
    """Convert OpenCV image (BGR) to PIL Image (RGB)."""
```

**Examples:**
```python
from imagenormaliser.utils import pil_to_cv2, cv2_to_pil
import cv2

# PIL -> OpenCV (BGR)
cv_img = pil_to_cv2(img)

# Use OpenCV functions
blurred = cv2.GaussianBlur(cv_img, (5, 5), 0)

# OpenCV -> PIL (RGB)
img = cv2_to_pil(blurred)
```

### Information & Validation

#### `get_image_info()`
```python
def get_image_info(image: Union[PILImage, ImageArray]) -> dict:
    """
    Get comprehensive image information.

    Returns dict with:
        - width, height
        - channels
        - mode (for PIL)
        - format
        - aspect_ratio
        - total_pixels
    """
```

**Example:**
```python
from imagenormaliser.utils import get_image_info

info = get_image_info(img)
print(f"Size: {info['width']}x{info['height']}")
print(f"Aspect ratio: {info['aspect_ratio']:.2f}")
print(f"Total pixels: {info['total_pixels']:,}")
```

#### `validate_image_dimensions()`
```python
def validate_image_dimensions(
    width: int,
    height: int,
    *,
    min_size: int = 1,
    max_size: int = 10000,
) -> None:
    """
    Validate image dimensions.

    Raises:
        InvalidDimensionsError: If dimensions invalid
    """
```

**Example:**
```python
from imagenormaliser.utils import validate_image_dimensions

# Will raise if dimensions invalid
validate_image_dimensions(1920, 1080, min_size=100, max_size=4096)
```

## Common Workflows

### 1. Normalize Image Resolution

```python
from imagenormaliser.utils import (
    load_image,
    resize_image,
    save_image,
    ResizeStrategy,
)

# Load image
img = load_image("input.jpg")

# Resize to standard resolution (preserve aspect)
resized = resize_image(img, (1920, 1080), ResizeStrategy.FIT)

# Save optimized
save_image(resized, "normalized.jpg", quality=95, optimize=True)
```

### 2. Batch Process with NumPy

```python
from imagenormaliser.utils import load_image, save_image
import numpy as np

# Load as numpy
arr = load_image("photo.jpg", as_numpy=True)

# Apply processing
brightened = np.clip(arr * 1.2, 0, 255).astype(np.uint8)

# Save
save_image(brightened, "brightened.jpg", quality=90)
```

### 3. Create Thumbnail

```python
from imagenormaliser.utils import (
    load_image,
    resize_image,
    save_image,
    ResizeStrategy,
)

img = load_image("large_photo.jpg")

# Create 200x200 thumbnail (fit within)
thumb = resize_image(img, (200, 200), ResizeStrategy.FIT)

save_image(thumb, "thumbnail.jpg", quality=85, optimize=True)
```

### 4. Format Conversion

```python
from imagenormaliser.utils import load_image, save_image, ImageFormat

# Load PNG
img = load_image("image.png")

# Save as optimized WEBP
save_image(img, "image.webp", quality=90, format=ImageFormat.WEBP)
```

### 5. Working with OpenCV

```python
from imagenormaliser.utils import load_image, pil_to_cv2, cv2_to_pil, save_image
import cv2

# Load image
img = load_image("photo.jpg")

# Convert to OpenCV format
cv_img = pil_to_cv2(img)

# Apply OpenCV operations
gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
blurred = cv2.GaussianBlur(gray, (5, 5), 0)
edges = cv2.Canny(blurred, 50, 150)

# Convert back to PIL for saving
result = cv2_to_pil(edges)
save_image(result, "edges.png")
```

## Performance Tips (Intel Mac x86)

### Memory Efficiency

```python
# For 16GB RAM, process large images efficiently:

# 1. Load as numpy when doing heavy processing
arr = load_image("large.jpg", as_numpy=True)  # More memory efficient

# 2. Use appropriate interpolation
from imagenormaliser.utils import resize_image
import cv2

# Faster (less quality)
resized = resize_image(arr, (800, 600), interpolation=cv2.INTER_LINEAR)

# Best quality (slower)
resized = resize_image(arr, (800, 600), interpolation=cv2.INTER_LANCZOS4)
```

### Batch Processing

```python
from pathlib import Path
from imagenormaliser.utils import load_image, resize_image, save_image, ResizeStrategy

def process_directory(input_dir: Path, output_dir: Path, target_size=(1024, 768)):
    """Process all images in a directory."""
    output_dir.mkdir(exist_ok=True)

    for img_path in input_dir.glob("*.jpg"):
        try:
            # Load
            img = load_image(img_path)

            # Resize
            resized = resize_image(img, target_size, ResizeStrategy.FIT)

            # Save
            output_path = output_dir / img_path.name
            save_image(resized, output_path, quality=90)

            print(f"✓ Processed {img_path.name}")

        except Exception as e:
            print(f"✗ Failed {img_path.name}: {e}")

# Usage
process_directory(Path("input/"), Path("output/"), target_size=(1920, 1080))
```

## Error Handling

All functions use custom exceptions for clear error handling:

```python
from imagenormaliser.utils import (
    load_image,
    save_image,
    ImageLoadError,
    ImageSaveError,
    InvalidDimensionsError,
)

try:
    img = load_image("photo.jpg")
    # ... process ...
    save_image(img, "output.jpg")

except FileNotFoundError as e:
    print(f"File not found: {e}")

except ImageLoadError as e:
    print(f"Failed to load image: {e}")

except ImageSaveError as e:
    print(f"Failed to save image: {e}")

except InvalidDimensionsError as e:
    print(f"Invalid dimensions: {e}")
```

## Type Hints

All functions include comprehensive type hints:

```python
from typing import Union, Tuple, Optional
from pathlib import Path
import numpy as np
from PIL import Image

# Type aliases for clarity
ImagePath = Union[str, Path]
ImageArray = np.ndarray
PILImage = Image.Image
Dimensions = Tuple[int, int]  # (width, height)
```

## Testing

Run comprehensive tests:

```bash
# Run all utils tests
pytest tests/test_image_utils.py -v

# Run with coverage
pytest tests/test_image_utils.py --cov=src/imagenormaliser/utils --cov-report=html

# Run specific test
pytest tests/test_image_utils.py::test_load_image_as_pil -v
```

## Performance Benchmarks (Intel Mac)

Typical performance on Intel Core i7:

| Operation | Image Size | Time |
|-----------|------------|------|
| Load (PIL) | 1920x1080 | ~50ms |
| Load (NumPy) | 1920x1080 | ~60ms |
| Resize (FIT) | 1920→1024 | ~30ms |
| Save (PNG, optimized) | 1024x768 | ~200ms |
| Save (JPEG, q=95) | 1024x768 | ~80ms |
| PIL↔NumPy conversion | 1920x1080 | ~5ms |

*Benchmarks approximate, actual performance varies by CPU load and image complexity*

## See Also

- **validators.py** - Input validation utilities (to be implemented)
- **Core module** - Business logic using these utilities
- **Services module** - High-level API with dependency injection
