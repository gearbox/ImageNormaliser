# Validators Module API Documentation

Complete API reference for `imagenormaliser.utils.validators`.

## Overview

The validators module provides comprehensive validation utilities for:
- File and directory paths
- Image formats and file types
- Parameter ranges and constraints
- Configuration settings
- Type-safe validation with clear error messages

## Table of Contents

- [Exceptions](#exceptions)
- [Path Validators](#path-validators)
- [Image Validators](#image-validators)
- [Parameter Validators](#parameter-validators)
- [Configuration Validators](#configuration-validators)
- [Settings Validation](#settings-validation)
- [Non-Raising Validators](#non-raising-validators)

---

## Exceptions

### ValidationError

Base exception for all validation errors.

```python
class ValidationError(Exception):
    """Base exception for validation errors."""
```

### PathValidationError

Raised when path validation fails.

```python
class PathValidationError(ValidationError):
    """Raised when path validation fails."""
```

### ParameterValidationError

Raised when parameter validation fails.

```python
class ParameterValidationError(ValidationError):
    """Raised when parameter validation fails."""
```

### FormatValidationError

Raised when format validation fails.

```python
class FormatValidationError(ValidationError):
    """Raised when format validation fails."""
```

---

## Path Validators

### validate_path_exists

Validate that a path exists.

```python
def validate_path_exists(
    path: PathLike,
    *,
    must_be_file: bool = False,
    must_be_dir: bool = False,
) -> Path
```

**Arguments:**
- `path`: Path to validate
- `must_be_file`: If True, path must be a file
- `must_be_dir`: If True, path must be a directory

**Returns:** Validated Path object

**Raises:** PathValidationError if validation fails

**Example:**
```python
from imagenormaliser.utils import validate_path_exists

# Basic validation
path = validate_path_exists("image.jpg")

# Must be a file
file_path = validate_path_exists("image.jpg", must_be_file=True)

# Must be a directory
dir_path = validate_path_exists("output", must_be_dir=True)
```

### validate_readable_path

Validate that a path exists and is readable.

```python
def validate_readable_path(path: PathLike) -> Path
```

**Arguments:**
- `path`: Path to validate

**Returns:** Validated Path object

**Raises:** PathValidationError if not readable

**Example:**
```python
readable_path = validate_readable_path("config.json")
```

### validate_writable_path

Validate that a path is writable.

```python
def validate_writable_path(
    path: PathLike,
    *,
    create_parents: bool = False,
) -> Path
```

**Arguments:**
- `path`: Path to validate
- `create_parents`: If True, create parent directories

**Returns:** Validated Path object

**Raises:** PathValidationError if not writable

**Example:**
```python
# Check if writable
output_path = validate_writable_path("output.jpg")

# Create parent directories
nested_path = validate_writable_path(
    "output/nested/file.jpg",
    create_parents=True
)
```

### validate_directory

Validate a directory path.

```python
def validate_directory(
    path: PathLike,
    *,
    must_exist: bool = True,
    create_if_missing: bool = False,
) -> Path
```

**Arguments:**
- `path`: Directory path to validate
- `must_exist`: If True, directory must exist
- `create_if_missing`: If True, create directory if missing

**Returns:** Validated Path object

**Raises:** PathValidationError if validation fails

**Example:**
```python
# Check existing directory
output_dir = validate_directory("output")

# Create if missing
new_dir = validate_directory("new_output", create_if_missing=True)
```

### validate_file_extension

Validate file extension.

```python
def validate_file_extension(
    path: PathLike,
    allowed_extensions: set[str],
    *,
    case_sensitive: bool = False,
) -> Path
```

**Arguments:**
- `path`: File path to validate
- `allowed_extensions`: Set of allowed extensions (without dots)
- `case_sensitive`: If True, case-sensitive comparison

**Returns:** Validated Path object

**Raises:** PathValidationError if extension not allowed

**Example:**
```python
# Validate image extension
image_path = validate_file_extension(
    "photo.jpg",
    {"jpg", "png", "webp"}
)

# Case-sensitive
config_path = validate_file_extension(
    "Config.JSON",
    {"json"},
    case_sensitive=False  # Will accept JSON, json, Json
)
```

### sanitize_path

Sanitize and normalize a path.

```python
def sanitize_path(
    path: PathLike,
    *,
    resolve: bool = True
) -> Path
```

**Arguments:**
- `path`: Path to sanitize
- `resolve`: If True, resolve to absolute path

**Returns:** Sanitized Path object

**Example:**
```python
# Sanitize with resolution
clean_path = sanitize_path("./images/../output/file.jpg")
# Returns absolute path

# Without resolution
clean_path = sanitize_path("~/images/file.jpg", resolve=False)
# Expands ~ but keeps relative
```

---

## Image Validators

### validate_image_format

Validate image format string.

```python
def validate_image_format(format_str: str) -> str
```

**Arguments:**
- `format_str`: Format string (e.g., "png", "jpg")

**Returns:** Normalized format string (lowercase)

**Raises:** FormatValidationError if format not supported

**Supported formats:** png, jpg, jpeg, webp, bmp, tiff

**Example:**
```python
# Validates and normalizes
fmt = validate_image_format("PNG")  # Returns "png"
fmt = validate_image_format("jpeg")  # Returns "jpg"
```

### validate_image_path

Validate an image file path.

```python
def validate_image_path(
    path: PathLike,
    *,
    must_exist: bool = True,
    check_format: bool = True,
) -> Path
```

**Arguments:**
- `path`: Image path to validate
- `must_exist`: If True, file must exist
- `check_format`: If True, validate file extension

**Returns:** Validated Path object

**Raises:** PathValidationError, FormatValidationError

**Example:**
```python
# Full validation
image_path = validate_image_path("photo.jpg")

# Skip format check
any_path = validate_image_path("file.dat", check_format=False)

# Allow non-existent
future_path = validate_image_path("output.png", must_exist=False)
```

### validate_output_path

Validate an output file path.

```python
def validate_output_path(
    path: PathLike,
    *,
    create_parents: bool = True,
    check_format: bool = True,
) -> Path
```

**Arguments:**
- `path`: Output path to validate
- `create_parents`: If True, create parent directories
- `check_format`: If True, validate file extension

**Returns:** Validated Path object

**Raises:** PathValidationError, FormatValidationError

**Supported output formats:** png, jpg, webp

**Example:**
```python
# Validate output with directory creation
output = validate_output_path("output/results/image.png")

# Skip format validation
output = validate_output_path("output.dat", check_format=False)
```

---

## Parameter Validators

### validate_range

Validate that a value is within a specified range.

```python
def validate_range(
    value: int | float,
    min_value: int | float | None = None,
    max_value: int | float | None = None,
    *,
    inclusive_min: bool = True,
    inclusive_max: bool = True,
    name: str = "value",
) -> int | float
```

**Arguments:**
- `value`: Value to validate
- `min_value`: Minimum allowed value (None for no minimum)
- `max_value`: Maximum allowed value (None for no maximum)
- `inclusive_min`: If True, minimum is inclusive (>=)
- `inclusive_max`: If True, maximum is inclusive (<=)
- `name`: Name for error messages

**Returns:** Validated value

**Raises:** ParameterValidationError if out of range

**Example:**
```python
# Basic range
value = validate_range(75, 0, 100)

# Exclusive boundaries
value = validate_range(5, 0, 10, inclusive_min=False)  # Must be > 0

# Named parameter
quality = validate_range(95, 0, 100, name="quality")
# Error message will mention "quality"
```

### validate_positive_int

Validate that an integer is positive.

```python
def validate_positive_int(
    value: int,
    *,
    name: str = "value",
    allow_zero: bool = False
) -> int
```

**Arguments:**
- `value`: Integer to validate
- `name`: Name for error messages
- `allow_zero`: If True, zero is allowed

**Returns:** Validated integer

**Raises:** ParameterValidationError if not positive

**Example:**
```python
# Must be positive (>= 1)
size = validate_positive_int(10)

# Allow zero
workers = validate_positive_int(0, allow_zero=True)
```

### validate_percentage

Validate that a value is a valid percentage (0-100).

```python
def validate_percentage(
    value: int | float,
    *,
    name: str = "value"
) -> int | float
```

**Arguments:**
- `value`: Value to validate
- `name`: Name for error messages

**Returns:** Validated value

**Raises:** ParameterValidationError if not 0-100

**Example:**
```python
quality = validate_percentage(95)
opacity = validate_percentage(50.5, name="opacity")
```

### validate_choice

Validate that a value is in a set of allowed choices.

```python
def validate_choice(
    value: str,
    allowed_choices: set[str],
    *,
    case_sensitive: bool = False,
    name: str = "value",
) -> str
```

**Arguments:**
- `value`: Value to validate
- `allowed_choices`: Set of allowed values
- `case_sensitive`: If True, case-sensitive comparison
- `name`: Name for error messages

**Returns:** Validated value (normalized if case_insensitive)

**Raises:** ParameterValidationError if not in choices

**Example:**
```python
# Case-insensitive (default)
device = validate_choice("CPU", {"cpu", "cuda"})  # Returns "cpu"

# Case-sensitive
mode = validate_choice("RGB", {"RGB", "RGBA"}, case_sensitive=True)
```

### validate_dimensions

Validate image dimensions.

```python
def validate_dimensions(
    width: int,
    height: int,
    *,
    min_size: int = 1,
    max_size: int = 10000,
) -> tuple[int, int]
```

**Arguments:**
- `width`: Image width
- `height`: Image height
- `min_size`: Minimum dimension
- `max_size`: Maximum dimension

**Returns:** Tuple of validated (width, height)

**Raises:** ParameterValidationError if invalid

**Example:**
```python
w, h = validate_dimensions(1920, 1080)

# Custom constraints
w, h = validate_dimensions(800, 600, min_size=100, max_size=2000)
```

---

## Configuration Validators

These validators are specialized for configuration parameters.

### validate_device

Validate device string (cpu, cuda, mps).

```python
def validate_device(device: str) -> str
```

**Example:**
```python
device = validate_device("cpu")  # Returns "cpu"
device = validate_device("CUDA")  # Returns "cuda"
```

### validate_log_level

Validate log level (DEBUG, INFO, WARNING, ERROR, CRITICAL).

```python
def validate_log_level(level: str) -> str
```

**Example:**
```python
level = validate_log_level("info")  # Returns "INFO"
```

### validate_log_format

Validate log format (json, text).

```python
def validate_log_format(format_str: str) -> str
```

**Example:**
```python
fmt = validate_log_format("JSON")  # Returns "json"
```

### validate_output_format

Validate output image format (png, jpg, webp).

```python
def validate_output_format(format_str: str) -> str
```

**Example:**
```python
fmt = validate_output_format("jpeg")  # Returns "jpg"
```

### validate_inpaint_model

Validate IOPaint model name.

```python
def validate_inpaint_model(model: str) -> str
```

**Supported models:** lama, ldm, zits, mat, fcf, manga, cv2, sd1.5, anything4, realisticVision1.4, sd2, sdxl, powerpaint

**Example:**
```python
model = validate_inpaint_model("LAMA")  # Returns "lama"
```

### validate_hd_strategy

Validate HD strategy (resize, crop, original).

```python
def validate_hd_strategy(strategy: str) -> str
```

**Example:**
```python
strategy = validate_hd_strategy("RESIZE")  # Returns "resize"
```

### validate_quality

Validate image quality (1-100).

```python
def validate_quality(quality: int) -> int
```

**Example:**
```python
quality = validate_quality(95)
```

### validate_batch_size

Validate batch size (must be positive).

```python
def validate_batch_size(batch_size: int) -> int
```

**Example:**
```python
batch = validate_batch_size(4)
```

### validate_num_workers

Validate number of workers (non-negative).

```python
def validate_num_workers(num_workers: int) -> int
```

**Example:**
```python
workers = validate_num_workers(4)
workers = validate_num_workers(0)  # Zero is valid
```

---

## Settings Validation

### validate_settings_dict

Validate a complete settings dictionary.

```python
def validate_settings_dict(
    settings: dict[str, Any]
) -> dict[str, Any]
```

**Arguments:**
- `settings`: Dictionary of settings to validate

**Returns:** Validated settings dictionary

**Raises:** ParameterValidationError if any setting invalid

**Recognized keys:**
- log_level, log_format
- inpaint_model, inpaint_device, inpaint_hd_strategy
- default_width, default_height, max_image_size
- batch_size, num_workers
- output_quality, output_format

**Example:**
```python
settings = {
    "log_level": "INFO",
    "inpaint_model": "lama",
    "inpaint_device": "cpu",
    "default_width": 1920,
    "default_height": 1080,
    "output_quality": 95,
}

validated = validate_settings_dict(settings)
# All values normalized and validated
```

---

## Non-Raising Validators

These functions return a tuple `(is_valid, error_message)` instead of raising exceptions.

### is_valid_path

Check if a path is valid without raising exceptions.

```python
def is_valid_path(path: PathLike) -> ValidatorResult
```

**Returns:** (is_valid: bool, error_message: str | None)

**Example:**
```python
is_valid, error = is_valid_path("image.jpg")
if is_valid:
    print("Path is valid")
else:
    print(f"Error: {error}")
```

### is_valid_image_path

Check if an image path is valid without raising exceptions.

```python
def is_valid_image_path(path: PathLike) -> ValidatorResult
```

**Returns:** (is_valid: bool, error_message: str | None)

**Example:**
```python
is_valid, error = is_valid_image_path("photo.jpg")
if not is_valid:
    print(f"Invalid: {error}")
```

### is_valid_range

Check if a value is in range without raising exceptions.

```python
def is_valid_range(
    value: int | float,
    min_value: int | float | None = None,
    max_value: int | float | None = None,
) -> ValidatorResult
```

**Returns:** (is_valid: bool, error_message: str | None)

**Example:**
```python
is_valid, error = is_valid_range(75, 0, 100)
if is_valid:
    print("Value in range")
```

---

## Usage Patterns

### Pattern 1: Validate User Input

```python
from imagenormaliser.utils import (
    validate_image_path,
    validate_output_path,
    validate_dimensions,
    ParameterValidationError,
    PathValidationError,
)

def process_image(input_path, output_path, width, height):
    try:
        # Validate paths
        input_path = validate_image_path(input_path)
        output_path = validate_output_path(output_path, create_parents=True)

        # Validate dimensions
        width, height = validate_dimensions(width, height)

        # Process image...

    except (ParameterValidationError, PathValidationError) as e:
        print(f"Validation error: {e}")
        return None
```

### Pattern 2: Validate Configuration

```python
from imagenormaliser.utils import validate_settings_dict

def load_config(config_dict):
    try:
        validated_config = validate_settings_dict(config_dict)
        return validated_config
    except ParameterValidationError as e:
        print(f"Invalid configuration: {e}")
        return None
```

### Pattern 3: Non-Raising Validation

```python
from imagenormaliser.utils import is_valid_image_path

def safe_process(image_path):
    is_valid, error = is_valid_image_path(image_path)

    if not is_valid:
        print(f"Warning: {error}")
        return None

    # Process image...
```

### Pattern 4: Custom Validation

```python
from imagenormaliser.utils import (
    validate_range,
    validate_choice,
    ParameterValidationError,
)

def validate_custom_params(config):
    try:
        # Validate each parameter
        config["threshold"] = validate_range(
            config["threshold"],
            0.0, 1.0,
            name="threshold"
        )

        config["mode"] = validate_choice(
            config["mode"],
            {"fast", "quality", "balanced"},
            name="mode"
        )

        return config
    except ParameterValidationError as e:
        print(f"Invalid parameter: {e}")
        return None
```

---

## Best Practices

1. **Use specific validators**: Choose the most specific validator for your use case
   ```python
   # Good
   quality = validate_quality(95)

   # Less specific
   quality = validate_range(95, 0, 100)
   ```

2. **Validate early**: Validate inputs as soon as they're received
   ```python
   def process_image(path, quality):
       # Validate immediately
       path = validate_image_path(path)
       quality = validate_quality(quality)

       # Then process...
   ```

3. **Use non-raising validators for optional validation**:
   ```python
   is_valid, _ = is_valid_image_path(optional_path)
   if is_valid:
       # Process if valid
       pass
   ```

4. **Provide meaningful names for errors**:
   ```python
   width = validate_range(
       width, 1, 10000,
       name="image_width"  # Clear in error messages
   )
   ```

5. **Combine validators for complex validation**:
   ```python
   def validate_output_config(path, quality, format):
       path = validate_output_path(path, create_parents=True)
       quality = validate_quality(quality)
       format = validate_output_format(format)
       return path, quality, format
   ```

---

## See Also

- [image_utils API](IMAGEUTILS_API.md) - Image manipulation utilities
- [settings.py](src/imagenormaliser/config/settings.py) - Configuration with Pydantic
- [demo_validators.py](demo_validators.py) - Interactive demonstrations

---

## Supported Configurations

### Image Formats
**Input:** png, jpg, jpeg, webp, bmp, tiff, tif
**Output:** png, jpg, webp

### Devices
cpu, cuda, mps

### Log Levels
DEBUG, INFO, WARNING, ERROR, CRITICAL

### Log Formats
json, text

### IOPaint Models
lama, ldm, zits, mat, fcf, manga, cv2, sd1.5, anything4, realisticVision1.4, sd2, sdxl, powerpaint

### HD Strategies
resize, crop, original
