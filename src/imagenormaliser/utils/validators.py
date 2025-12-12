"""
Input, path, and parameter validation utilities.

Provides validators for:
- File and directory paths
- Image formats and extensions
- Configuration parameters
- Input ranges and constraints

Designed for type-safe validation with clear error messages.
"""

import os
from pathlib import Path
from typing import Any, TypeAlias

from loguru import logger

# Type aliases
PathLike: TypeAlias = str | Path
ValidatorResult: TypeAlias = tuple[bool, str | None]  # (is_valid, error_message)


class ValidationError(Exception):
    """Base exception for validation errors."""

    pass


class PathValidationError(ValidationError):
    """Raised when path validation fails."""

    pass


class ParameterValidationError(ValidationError):
    """Raised when parameter validation fails."""

    pass


class FormatValidationError(ValidationError):
    """Raised when format validation fails."""

    pass


# Supported formats and devices
SUPPORTED_IMAGE_FORMATS = {"png", "jpg", "jpeg", "webp", "bmp", "tiff", "tif"}
SUPPORTED_OUTPUT_FORMATS = {"png", "jpg", "jpeg", "webp"}
SUPPORTED_DEVICES = {"cpu", "cuda", "mps"}
SUPPORTED_LOG_LEVELS = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
SUPPORTED_LOG_FORMATS = {"json", "text"}
SUPPORTED_HD_STRATEGIES = {"resize", "crop", "original"}

# IOPaint models (from settings.py comments)
SUPPORTED_INPAINT_MODELS = {
    "lama",
    "ldm",
    "zits",
    "mat",
    "fcf",
    "manga",
    "cv2",
    "sd1.5",
    "anything4",
    "realisticVision1.4",
    "sd2",
    "sdxl",
    "powerpaint",
}


def validate_path_exists(
    path: PathLike,
    *,
    must_be_file: bool = False,
    must_be_dir: bool = False,
) -> Path:
    """
    Validate that a path exists.

    Args:
        path: Path to validate
        must_be_file: If True, path must be a file
        must_be_dir: If True, path must be a directory

    Returns:
        Validated Path object

    Raises:
        PathValidationError: If path doesn't exist or doesn't meet requirements

    Example:
        >>> validate_path_exists("image.jpg", must_be_file=True)
        PosixPath('image.jpg')
    """
    path_obj = Path(path)

    if not path_obj.exists():
        raise PathValidationError(f"Path does not exist: {path}")

    if must_be_file and not path_obj.is_file():
        raise PathValidationError(f"Path is not a file: {path}")

    if must_be_dir and not path_obj.is_dir():
        raise PathValidationError(f"Path is not a directory: {path}")

    return path_obj


def validate_readable_path(path: PathLike) -> Path:
    """
    Validate that a path exists and is readable.

    Args:
        path: Path to validate

    Returns:
        Validated Path object

    Raises:
        PathValidationError: If path doesn't exist or isn't readable

    Example:
        >>> validate_readable_path("config.env")
        PosixPath('config.env')
    """
    path_obj = validate_path_exists(path)

    if not os.access(path_obj, os.R_OK):
        raise PathValidationError(f"Path is not readable: {path}")

    return path_obj


def validate_writable_path(
    path: PathLike,
    *,
    create_parents: bool = False,
) -> Path:
    """
    Validate that a path is writable.

    For existing paths, checks write permissions.
    For non-existing paths, checks parent directory is writable.

    Args:
        path: Path to validate
        create_parents: If True, create parent directories

    Returns:
        Validated Path object

    Raises:
        PathValidationError: If path is not writable

    Example:
        >>> validate_writable_path("output/image.jpg", create_parents=True)
        PosixPath('output/image.jpg')
    """
    path_obj = Path(path)

    if path_obj.exists():
        # Check if existing path is writable
        if not os.access(path_obj, os.W_OK):
            raise PathValidationError(f"Path is not writable: {path}")
    else:
        # Check if parent directory exists and is writable
        parent = path_obj.parent

        if not parent.exists():
            if create_parents:
                try:
                    parent.mkdir(parents=True, exist_ok=True)
                    logger.debug(f"Created parent directories: {parent}")
                except OSError as e:
                    raise PathValidationError(
                        f"Cannot create parent directories for {path}: {e}"
                    ) from e
            else:
                raise PathValidationError(f"Parent directory does not exist: {parent}")

        if not os.access(parent, os.W_OK):
            raise PathValidationError(f"Parent directory is not writable: {parent}")

    return path_obj


def validate_directory(
    path: PathLike,
    *,
    must_exist: bool = True,
    create_if_missing: bool = False,
) -> Path:
    """
    Validate a directory path.

    Args:
        path: Directory path to validate
        must_exist: If True, directory must exist
        create_if_missing: If True, create directory if it doesn't exist

    Returns:
        Validated Path object

    Raises:
        PathValidationError: If validation fails

    Example:
        >>> validate_directory("output", create_if_missing=True)
        PosixPath('output')
    """
    path_obj = Path(path)

    if path_obj.exists():
        if not path_obj.is_dir():
            raise PathValidationError(f"Path exists but is not a directory: {path}")
    else:
        if must_exist and not create_if_missing:
            raise PathValidationError(f"Directory does not exist: {path}")

        if create_if_missing:
            try:
                path_obj.mkdir(parents=True, exist_ok=True)
                logger.debug(f"Created directory: {path_obj}")
            except OSError as e:
                raise PathValidationError(f"Cannot create directory {path}: {e}") from e

    return path_obj


def validate_file_extension(
    path: PathLike,
    allowed_extensions: set[str],
    *,
    case_sensitive: bool = False,
) -> Path:
    """
    Validate file extension.

    Args:
        path: File path to validate
        allowed_extensions: Set of allowed extensions (without dots)
        case_sensitive: If True, perform case-sensitive comparison

    Returns:
        Validated Path object

    Raises:
        PathValidationError: If extension is not allowed

    Example:
        >>> validate_file_extension("image.jpg", {"jpg", "png"})
        PosixPath('image.jpg')
    """
    path_obj = Path(path)
    ext = path_obj.suffix.lstrip(".")

    if not case_sensitive:
        ext = ext.lower()
        allowed_extensions = {e.lower() for e in allowed_extensions}

    if ext not in allowed_extensions:
        raise PathValidationError(
            f"Invalid file extension '{ext}'. Allowed: {', '.join(sorted(allowed_extensions))}"
        )

    return path_obj


def sanitize_path(path: PathLike, *, resolve: bool = True) -> Path:
    """
    Sanitize and normalize a path.

    Args:
        path: Path to sanitize
        resolve: If True, resolve to absolute path

    Returns:
        Sanitized Path object

    Example:
        >>> sanitize_path("./images/../output/file.jpg")
        PosixPath('/absolute/path/output/file.jpg')
    """
    path_obj = Path(path)

    # Expand user home directory
    path_obj = path_obj.expanduser()

    # Resolve to absolute path if requested
    if resolve:
        path_obj = path_obj.resolve()

    return path_obj


def validate_image_format(format_str: str) -> str:
    """
    Validate image format string.

    Args:
        format_str: Format string (e.g., "png", "jpg")

    Returns:
        Normalized format string (lowercase)

    Raises:
        FormatValidationError: If format is not supported

    Example:
        >>> validate_image_format("PNG")
        'png'
    """
    fmt = format_str.lower().strip()

    # Normalize jpeg variants
    if fmt == "jpeg":
        fmt = "jpg"

    if fmt not in SUPPORTED_IMAGE_FORMATS:
        raise FormatValidationError(
            f"Unsupported image format '{format_str}'. "
            f"Supported: {', '.join(sorted(SUPPORTED_IMAGE_FORMATS))}"
        )

    return fmt


def validate_image_path(
    path: PathLike,
    *,
    must_exist: bool = True,
    check_format: bool = True,
) -> Path:
    """
    Validate an image file path.

    Args:
        path: Image path to validate
        must_exist: If True, file must exist
        check_format: If True, validate file extension

    Returns:
        Validated Path object

    Raises:
        PathValidationError: If path validation fails
        FormatValidationError: If format is invalid

    Example:
        >>> validate_image_path("photo.jpg")
        PosixPath('photo.jpg')
    """
    path_obj = Path(path)

    if must_exist:
        path_obj = validate_path_exists(path_obj, must_be_file=True)
        path_obj = validate_readable_path(path_obj)

    if check_format:
        path_obj = validate_file_extension(path_obj, SUPPORTED_IMAGE_FORMATS)

    return path_obj


def validate_output_path(
    path: PathLike,
    *,
    create_parents: bool = True,
    check_format: bool = True,
) -> Path:
    """
    Validate an output file path.

    Args:
        path: Output path to validate
        create_parents: If True, create parent directories
        check_format: If True, validate file extension

    Returns:
        Validated Path object

    Raises:
        PathValidationError: If path validation fails
        FormatValidationError: If format is invalid

    Example:
        >>> validate_output_path("output/result.png")
        PosixPath('output/result.png')
    """
    path_obj = validate_writable_path(path, create_parents=create_parents)

    if check_format:
        path_obj = validate_file_extension(path_obj, SUPPORTED_OUTPUT_FORMATS)

    return path_obj


def validate_range(
    value: int | float,
    min_value: int | float | None = None,
    max_value: int | float | None = None,
    *,
    inclusive_min: bool = True,
    inclusive_max: bool = True,
    name: str = "value",
) -> int | float:
    """
    Validate that a value is within a specified range.

    Args:
        value: Value to validate
        min_value: Minimum allowed value (None for no minimum)
        max_value: Maximum allowed value (None for no maximum)
        inclusive_min: If True, minimum is inclusive
        inclusive_max: If True, maximum is inclusive
        name: Name of the value for error messages

    Returns:
        Validated value

    Raises:
        ParameterValidationError: If value is out of range

    Example:
        >>> validate_range(75, 0, 100, name="quality")
        75
    """
    if min_value is not None:
        if inclusive_min:
            if value < min_value:
                raise ParameterValidationError(f"{name} must be >= {min_value}, got {value}")
        elif value <= min_value:
            raise ParameterValidationError(f"{name} must be > {min_value}, got {value}")

    if max_value is not None:
        if inclusive_max:
            if value > max_value:
                raise ParameterValidationError(f"{name} must be <= {max_value}, got {value}")
        elif value >= max_value:
            raise ParameterValidationError(f"{name} must be < {max_value}, got {value}")

    return value


def validate_positive_int(value: int, *, name: str = "value", allow_zero: bool = False) -> int:
    """
    Validate that an integer is positive.

    Args:
        value: Integer to validate
        name: Name for error messages
        allow_zero: If True, zero is allowed

    Returns:
        Validated integer

    Raises:
        ParameterValidationError: If value is not positive

    Example:
        >>> validate_positive_int(10, name="batch_size")
        10
    """
    min_val = 0 if allow_zero else 1

    if value < min_val:
        msg = f"{name} must be >= {min_val}, got {value}"
        raise ParameterValidationError(msg)

    return value


def validate_percentage(value: int | float, *, name: str = "value") -> int | float:
    """
    Validate that a value is a valid percentage (0-100).

    Args:
        value: Value to validate
        name: Name for error messages

    Returns:
        Validated value

    Raises:
        ParameterValidationError: If value is not a valid percentage

    Example:
        >>> validate_percentage(95, name="quality")
        95
    """
    return validate_range(value, 0, 100, name=name)


def validate_choice(
    value: str,
    allowed_choices: set[str],
    *,
    case_sensitive: bool = False,
    name: str = "value",
) -> str:
    """
    Validate that a value is in a set of allowed choices.

    Args:
        value: Value to validate
        allowed_choices: Set of allowed values
        case_sensitive: If True, perform case-sensitive comparison
        name: Name for error messages

    Returns:
        Validated value (normalized if case_insensitive)

    Raises:
        ParameterValidationError: If value is not in allowed choices

    Example:
        >>> validate_choice("cpu", {"cpu", "cuda"}, name="device")
        'cpu'
    """
    check_value = value if case_sensitive else value.lower()
    check_choices = allowed_choices if case_sensitive else {c.lower() for c in allowed_choices}

    if check_value not in check_choices:
        raise ParameterValidationError(
            f"Invalid {name} '{value}'. Allowed: {', '.join(sorted(allowed_choices))}"
        )

    return check_value


def validate_device(device: str) -> str:
    """
    Validate device string.

    Args:
        device: Device string (cpu, cuda, mps)

    Returns:
        Validated device string (lowercase)

    Raises:
        ParameterValidationError: If device is not supported

    Example:
        >>> validate_device("CPU")
        'cpu'
    """
    return validate_choice(device, SUPPORTED_DEVICES, name="device")


def validate_log_level(level: str) -> str:
    """
    Validate log level string.

    Args:
        level: Log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)

    Returns:
        Validated log level (uppercase)

    Raises:
        ParameterValidationError: If log level is invalid

    Example:
        >>> validate_log_level("info")
        'INFO'
    """
    return validate_choice(level, SUPPORTED_LOG_LEVELS, name="log_level").upper()


def validate_log_format(format_str: str) -> str:
    """
    Validate log format string.

    Args:
        format_str: Log format (json, text)

    Returns:
        Validated log format (lowercase)

    Raises:
        ParameterValidationError: If log format is invalid

    Example:
        >>> validate_log_format("JSON")
        'json'
    """
    return validate_choice(format_str, SUPPORTED_LOG_FORMATS, name="log_format")


def validate_output_format(format_str: str) -> str:
    """
    Validate output image format.

    Args:
        format_str: Output format (png, jpg, webp)

    Returns:
        Validated format (lowercase)

    Raises:
        ParameterValidationError: If format is not supported for output

    Example:
        >>> validate_output_format("PNG")
        'png'
    """
    fmt = format_str.lower().strip()

    # Normalize jpeg variants
    if fmt == "jpeg":
        fmt = "jpg"

    return validate_choice(fmt, SUPPORTED_OUTPUT_FORMATS, name="output_format")


def validate_inpaint_model(model: str) -> str:
    """
    Validate IOPaint model name.

    Args:
        model: Model name

    Returns:
        Validated model name (lowercase)

    Raises:
        ParameterValidationError: If model is not supported

    Example:
        >>> validate_inpaint_model("lama")
        'lama'
    """
    return validate_choice(model, SUPPORTED_INPAINT_MODELS, name="inpaint_model")


def validate_hd_strategy(strategy: str) -> str:
    """
    Validate HD strategy for IOPaint.

    Args:
        strategy: HD strategy (resize, crop, original)

    Returns:
        Validated strategy (lowercase)

    Raises:
        ParameterValidationError: If strategy is not supported

    Example:
        >>> validate_hd_strategy("resize")
        'resize'
    """
    return validate_choice(strategy, SUPPORTED_HD_STRATEGIES, name="hd_strategy")


def validate_quality(quality: int) -> int:
    """
    Validate image quality parameter.

    Args:
        quality: Quality value (1-100)

    Returns:
        Validated quality value

    Raises:
        ParameterValidationError: If quality is out of range

    Example:
        >>> validate_quality(95)
        95
    """
    return int(validate_percentage(quality, name="quality"))


def validate_dimensions(
    width: int,
    height: int,
    *,
    min_size: int = 1,
    max_size: int = 10000,
) -> tuple[int, int]:
    """
    Validate image dimensions.

    Args:
        width: Image width
        height: Image height
        min_size: Minimum dimension
        max_size: Maximum dimension

    Returns:
        Tuple of validated (width, height)

    Raises:
        ParameterValidationError: If dimensions are invalid

    Example:
        >>> validate_dimensions(1920, 1080)
        (1920, 1080)
    """
    try:
        w = validate_range(width, min_size, max_size, name="width")
        h = validate_range(height, min_size, max_size, name="height")
        return (int(w), int(h))
    except ParameterValidationError as e:
        raise ParameterValidationError(f"Invalid dimensions: {e}") from e


def validate_batch_size(batch_size: int) -> int:
    """
    Validate batch size parameter.

    Args:
        batch_size: Batch size (must be positive)

    Returns:
        Validated batch size

    Raises:
        ParameterValidationError: If batch size is invalid

    Example:
        >>> validate_batch_size(4)
        4
    """
    return validate_positive_int(batch_size, name="batch_size")


def validate_num_workers(num_workers: int) -> int:
    """
    Validate number of workers parameter.

    Args:
        num_workers: Number of workers (must be non-negative)

    Returns:
        Validated number of workers

    Raises:
        ParameterValidationError: If num_workers is invalid

    Example:
        >>> validate_num_workers(4)
        4
    """
    return validate_positive_int(num_workers, name="num_workers", allow_zero=True)


def validate_settings_dict(settings: dict[str, Any]) -> dict[str, Any]:
    """
    Validate a settings dictionary.

    Validates common settings parameters and returns validated dictionary.

    Args:
        settings: Dictionary of settings to validate

    Returns:
        Validated settings dictionary

    Raises:
        ParameterValidationError: If any setting is invalid

    Example:
        >>> settings = {"log_level": "INFO", "inpaint_device": "cpu"}
        >>> validate_settings_dict(settings)
        {'log_level': 'INFO', 'inpaint_device': 'cpu'}
    """
    validated: dict[str, Any] = {}

    # Log settings
    if "log_level" in settings:
        validated["log_level"] = validate_log_level(settings["log_level"])

    if "log_format" in settings:
        validated["log_format"] = validate_log_format(settings["log_format"])

    # IOPaint settings
    if "inpaint_model" in settings:
        validated["inpaint_model"] = validate_inpaint_model(settings["inpaint_model"])

    if "inpaint_device" in settings:
        validated["inpaint_device"] = validate_device(settings["inpaint_device"])

    if "inpaint_hd_strategy" in settings:
        validated["inpaint_hd_strategy"] = validate_hd_strategy(settings["inpaint_hd_strategy"])

    # Dimension settings
    if "default_width" in settings and "default_height" in settings:
        w, h = validate_dimensions(settings["default_width"], settings["default_height"])
        validated["default_width"] = w
        validated["default_height"] = h

    if "max_image_size" in settings:
        validated["max_image_size"] = validate_positive_int(
            settings["max_image_size"], name="max_image_size"
        )

    # Performance settings
    if "batch_size" in settings:
        validated["batch_size"] = validate_batch_size(settings["batch_size"])

    if "num_workers" in settings:
        validated["num_workers"] = validate_num_workers(settings["num_workers"])

    # Output settings
    if "output_quality" in settings:
        validated["output_quality"] = validate_quality(settings["output_quality"])

    if "output_format" in settings:
        validated["output_format"] = validate_output_format(settings["output_format"])

    # Copy any other settings that don't need validation
    for key, value in settings.items():
        if key not in validated:
            validated[key] = value

    return validated


def is_valid_path(path: PathLike) -> ValidatorResult:
    """
    Check if a path is valid without raising exceptions.

    Args:
        path: Path to check

    Returns:
        Tuple of (is_valid, error_message)

    Example:
        >>> is_valid, error = is_valid_path("image.jpg")
        >>> if is_valid:
        ...     print("Path is valid")
    """
    try:
        validate_path_exists(path)
        return (True, None)
    except PathValidationError as e:
        return (False, str(e))


def is_valid_image_path(path: PathLike) -> ValidatorResult:
    """
    Check if an image path is valid without raising exceptions.

    Args:
        path: Image path to check

    Returns:
        Tuple of (is_valid, error_message)

    Example:
        >>> is_valid, error = is_valid_image_path("photo.jpg")
    """
    try:
        validate_image_path(path)
        return (True, None)
    except (PathValidationError, FormatValidationError) as e:
        return (False, str(e))


def is_valid_range(
    value: int | float,
    min_value: int | float | None = None,
    max_value: int | float | None = None,
) -> ValidatorResult:
    """
    Check if a value is in range without raising exceptions.

    Args:
        value: Value to check
        min_value: Minimum value
        max_value: Maximum value

    Returns:
        Tuple of (is_valid, error_message)

    Example:
        >>> is_valid, error = is_valid_range(75, 0, 100)
    """
    try:
        validate_range(value, min_value, max_value)
        return (True, None)
    except ParameterValidationError as e:
        return (False, str(e))
