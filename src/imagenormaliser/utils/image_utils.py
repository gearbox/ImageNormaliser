"""
Image manipulation utilities.

Provides functions for:
- Image loading/saving with multiple format support
- Resolution calculations with aspect ratio preservation
- Format conversions between PIL, OpenCV, and NumPy
- Validation and error handling

Optimized for Intel Mac (x86) with efficient memory usage.
"""

from enum import Enum
from pathlib import Path
from typing import TypeAlias

import cv2
import numpy as np
from loguru import logger
from PIL import Image


class ImageFormat(str, Enum):
    """Supported image formats."""

    PNG = "png"
    JPEG = "jpg"
    WEBP = "webp"
    BMP = "bmp"
    TIFF = "tiff"


class ResizeStrategy(str, Enum):
    """Resize strategy options."""

    FIT = "fit"  # Fit within dimensions, preserve aspect ratio
    FILL = "fill"  # Fill dimensions, preserve aspect ratio, may crop
    EXACT = "exact"  # Exact dimensions, may distort
    PAD = "pad"  # Fit with padding to exact dimensions


# Type aliases for clarity
ImagePath: TypeAlias = str | Path
ImageArray: TypeAlias = np.ndarray
PILImage: TypeAlias = Image.Image
Dimensions: TypeAlias = tuple[int, int]  # (width, height)


class ImageLoadError(Exception):
    """Raised when image loading fails."""

    pass


class ImageSaveError(Exception):
    """Raised when image saving fails."""

    pass


class InvalidDimensionsError(Exception):
    """Raised when dimensions are invalid."""

    pass


def load_image(
    path: ImagePath,
    *,
    as_numpy: bool = False,
    as_rgb: bool = True,
) -> PILImage | ImageArray:
    """
    Load an image from file.

    Args:
        path: Path to the image file
        as_numpy: If True, return as numpy array; otherwise return PIL Image
        as_rgb: If True, ensure RGB color space; otherwise keep original

    Returns:
        PIL Image or numpy array depending on as_numpy parameter

    Raises:
        ImageLoadError: If image cannot be loaded
        FileNotFoundError: If file doesn't exist

    Example:
        >>> img = load_image("photo.jpg")
        >>> arr = load_image("photo.jpg", as_numpy=True)
    """
    path = Path(path)

    if not path.exists():
        raise FileNotFoundError(f"Image not found: {path}")

    if not path.is_file():
        raise ImageLoadError(f"Path is not a file: {path}")

    try:
        # Load with PIL for better format support
        img = Image.open(path)

        # Convert to RGB if requested
        if as_rgb and img.mode != "RGB":
            logger.debug(f"Converting image from {img.mode} to RGB")
            img = img.convert("RGB")

        # Convert to numpy if requested
        return np.array(img) if as_numpy else img
    except Exception as e:
        raise ImageLoadError(f"Failed to load image {path}: {e}") from e


def save_image(
    image: PILImage | ImageArray,
    path: ImagePath,
    *,
    quality: int = 95,
    optimize: bool = True,
    format: ImageFormat | None = None,
) -> Path:
    """
    Save an image to file.

    Args:
        image: PIL Image or numpy array to save
        path: Destination path
        quality: JPEG/WEBP quality (1-100), higher is better
        optimize: Enable optimization for smaller file size
        format: Force specific format; if None, infer from extension

    Returns:
        Path to saved file

    Raises:
        ImageSaveError: If image cannot be saved
        ValueError: If quality is out of range

    Example:
        >>> save_image(img, "output.jpg", quality=90)
        >>> save_image(arr, "output.png", optimize=True)
    """
    if not 1 <= quality <= 100:
        raise ValueError(f"Quality must be 1-100, got {quality}")

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    try:
        # Convert numpy array to PIL if needed
        pil_image: PILImage
        pil_image = numpy_to_pil(image) if isinstance(image, np.ndarray) else image
        # Determine format
        if format is None:
            # Infer from extension
            ext = path.suffix.lower().lstrip(".")
            if ext == "jpg":
                ext = "jpeg"
            save_format = ext.upper()
        else:
            save_format = format.value.upper()
            if save_format == "JPG":
                save_format = "JPEG"

        # Save with format-specific parameters
        if save_format in ("JPEG", "WEBP"):
            pil_image.save(path, format=save_format, quality=quality, optimize=optimize)
        elif save_format == "PNG":
            # PNG compression level (0-9)
            compress_level = 9 if optimize else 6
            pil_image.save(
                path, format=save_format, compress_level=compress_level, optimize=optimize
            )
        else:
            pil_image.save(path, format=save_format, optimize=optimize)
        logger.debug(f"Saved image to {path} (format: {save_format}, quality: {quality})")

        return path

    except Exception as e:
        raise ImageSaveError(f"Failed to save image to {path}: {e}") from e


def calculate_resize_dimensions(
    current_size: Dimensions,
    target_size: Dimensions,
    strategy: ResizeStrategy = ResizeStrategy.FIT,
    *,
    max_size: int | None = None,
) -> Dimensions:  # sourcery skip: merge-duplicate-blocks, remove-redundant-if
    """
    Calculate new dimensions for resizing.

    Args:
        current_size: Current (width, height)
        target_size: Target (width, height)
        strategy: How to resize (fit, fill, exact, pad)
        max_size: Optional maximum dimension (width or height)

    Returns:
        New (width, height)

    Raises:
        InvalidDimensionsError: If dimensions are invalid

    Example:
        >>> calculate_resize_dimensions((1920, 1080), (1024, 768), ResizeStrategy.FIT)
        (1024, 576)
    """
    curr_w, curr_h = current_size
    target_w, target_h = target_size

    if curr_w <= 0 or curr_h <= 0:
        raise InvalidDimensionsError(f"Invalid current size: {current_size}")

    if target_w <= 0 or target_h <= 0:
        raise InvalidDimensionsError(f"Invalid target size: {target_size}")

    if strategy == ResizeStrategy.EXACT:
        new_w, new_h = target_w, target_h

    elif strategy == ResizeStrategy.FIT:
        # Fit within dimensions, preserve aspect ratio
        new_w, new_h = _calculate_fit_dimensions(current_size, target_size)

    elif strategy == ResizeStrategy.FILL:
        # Fill dimensions, preserve aspect ratio (may crop)
        new_w, new_h = _calculate_fill_dimensions(current_size, target_size)

    elif strategy == ResizeStrategy.PAD:
        # Same as FIT for dimension calculation (padding applied during resize)
        new_w, new_h = _calculate_fit_dimensions(current_size, target_size)

    else:
        raise ValueError(f"Unknown resize strategy: {strategy}")

    # Apply max_size constraint if specified
    if max_size is not None and (new_w > max_size or new_h > max_size):
        scale = max_size / max(new_w, new_h)
        new_w = int(new_w * scale)
        new_h = int(new_h * scale)

    # Ensure dimensions are at least 1
    new_w = max(1, new_w)
    new_h = max(1, new_h)

    return (new_w, new_h)


def _calculate_fit_dimensions(
    current_size: Dimensions,
    target_size: Dimensions,
) -> Dimensions:
    """
    Calculate dimensions to fit within target while preserving aspect ratio.

    Args:
        current_size: Current (width, height)
        target_size: Target (width, height)

    Returns:
        New (width, height) that fits within target
    """
    curr_w, curr_h = current_size
    target_w, target_h = target_size

    # Calculate aspect ratios
    curr_aspect = curr_w / curr_h
    target_aspect = target_w / target_h

    if curr_aspect > target_aspect:
        # Width is the limiting factor
        new_w = target_w
        new_h = int(target_w / curr_aspect)
    else:
        # Height is the limiting factor
        new_h = target_h
        new_w = int(target_h * curr_aspect)

    return (new_w, new_h)


def _calculate_fill_dimensions(
    current_size: Dimensions,
    target_size: Dimensions,
) -> Dimensions:
    """
    Calculate dimensions to fill target while preserving aspect ratio.

    Args:
        current_size: Current (width, height)
        target_size: Target (width, height)

    Returns:
        New (width, height) that fills target (may exceed)
    """
    curr_w, curr_h = current_size
    target_w, target_h = target_size

    # Calculate aspect ratios
    curr_aspect = curr_w / curr_h
    target_aspect = target_w / target_h

    if curr_aspect > target_aspect:
        # Height is the limiting factor
        new_h = target_h
        new_w = int(target_h * curr_aspect)
    else:
        # Width is the limiting factor
        new_w = target_w
        new_h = int(target_w / curr_aspect)

    return (new_w, new_h)


def resize_image(
    image: PILImage | ImageArray,
    target_size: Dimensions,
    strategy: ResizeStrategy = ResizeStrategy.FIT,
    *,
    max_size: int | None = None,
    interpolation: int = cv2.INTER_LANCZOS4,
) -> PILImage | ImageArray:
    """
    Resize an image to target dimensions.

    Args:
        image: PIL Image or numpy array
        target_size: Target (width, height)
        strategy: Resize strategy
        max_size: Optional maximum dimension
        interpolation: OpenCV interpolation method (for numpy arrays)

    Returns:
        Resized image in same format as input

    Example:
        >>> resized = resize_image(img, (1024, 768), ResizeStrategy.FIT)
    """
    # Get current size
    if isinstance(image, np.ndarray):
        curr_h, curr_w = image.shape[:2]
        current_size = (curr_w, curr_h)
        is_numpy = True
    else:
        current_size = image.size
        is_numpy = False

    # Calculate new dimensions
    new_size = calculate_resize_dimensions(current_size, target_size, strategy, max_size=max_size)

    # Skip resize if dimensions unchanged
    if new_size == current_size:
        logger.debug("Image already at target size, skipping resize")
        return image

    logger.debug(f"Resizing from {current_size} to {new_size} using {strategy.value}")

    if is_numpy:
        # cv2.resize expects (width, height) for dsize
        # Type narrowing: at this point, image is ImageArray (np.ndarray)
        assert isinstance(image, np.ndarray)
        return cv2.resize(image, dsize=new_size, interpolation=interpolation)
    else:
        # Use PIL
        # Type narrowing: at this point, image is PILImage
        assert isinstance(image, Image.Image)
        # Map PIL resize methods
        pil_methods: dict[int, Image.Resampling] = {
            cv2.INTER_NEAREST: Image.Resampling.NEAREST,
            cv2.INTER_LINEAR: Image.Resampling.BILINEAR,
            cv2.INTER_CUBIC: Image.Resampling.BICUBIC,
            cv2.INTER_LANCZOS4: Image.Resampling.LANCZOS,
        }
        pil_method = pil_methods.get(interpolation, Image.Resampling.LANCZOS)
        return image.resize(new_size, pil_method)


def pil_to_numpy(image: PILImage) -> ImageArray:
    """
    Convert PIL Image to numpy array.

    Args:
        image: PIL Image

    Returns:
        Numpy array (H, W, C) in RGB format

    Example:
        >>> arr = pil_to_numpy(img)
    """
    return np.array(image)


def numpy_to_pil(array: ImageArray) -> PILImage:
    """
    Convert numpy array to PIL Image.

    Args:
        array: Numpy array (H, W, C) in RGB or (H, W) for grayscale

    Returns:
        PIL Image

    Raises:
        ValueError: If array shape is invalid

    Example:
        >>> img = numpy_to_pil(arr)
    """
    if array.ndim == 2:
        # Grayscale
        mode = "L"
    elif array.ndim == 3:
        if array.shape[2] == 3:
            mode = "RGB"
        elif array.shape[2] == 4:
            mode = "RGBA"
        else:
            raise ValueError(f"Invalid array shape: {array.shape}")
    else:
        raise ValueError(f"Invalid array dimensions: {array.ndim}")

    # Ensure uint8
    if array.dtype != np.uint8:
        array = array.astype(np.uint8)

    return Image.fromarray(array, mode=mode)


def pil_to_cv2(image: PILImage) -> ImageArray:
    """
    Convert PIL Image to OpenCV format (BGR).

    Args:
        image: PIL Image

    Returns:
        Numpy array (H, W, C) in BGR format for OpenCV

    Example:
        >>> cv_img = pil_to_cv2(img)
    """
    # Convert to numpy (RGB)
    arr = np.array(image)

    # Convert RGB to BGR for OpenCV
    if arr.ndim == 3 and arr.shape[2] == 3:
        arr = cv2.cvtColor(arr, cv2.COLOR_RGB2BGR)

    return arr


def cv2_to_pil(array: ImageArray) -> PILImage:
    """
    Convert OpenCV image (BGR) to PIL Image.

    Args:
        array: Numpy array (H, W, C) in BGR format

    Returns:
        PIL Image in RGB

    Example:
        >>> img = cv2_to_pil(cv_img)
    """
    # Convert BGR to RGB
    if array.ndim == 3 and array.shape[2] == 3:
        arr = cv2.cvtColor(array, cv2.COLOR_BGR2RGB)
    else:
        arr = array

    return numpy_to_pil(arr)


def get_image_info(image: PILImage | ImageArray) -> dict:
    """
    Get information about an image.

    Args:
        image: PIL Image or numpy array

    Returns:
        Dictionary with image information

    Example:
        >>> info = get_image_info(img)
        >>> print(f"Size: {info['width']}x{info['height']}")
    """
    if isinstance(image, np.ndarray):
        height, width = image.shape[:2]
        channels = image.shape[2] if image.ndim == 3 else 1
        image_mode = "unknown"
        image_format = "numpy"
    elif isinstance(image, Image.Image):
        width, height = image.size
        image_mode = image.mode
        image_format = image.format or "unknown"
        # Determine channels from mode
        if image_mode in ("L", "P"):
            channels = 1
        elif image_mode == "RGB":
            channels = 3
        elif image_mode == "RGBA":
            channels = 4
        else:
            channels = len(image_mode)
    else:
        # This should never happen if type hints are correct
        raise TypeError(f"Expected PILImage or ImageArray, got {type(image)}")

    return {
        "width": width,
        "height": height,
        "channels": channels,
        "mode": image_mode,
        "format": image_format,
        "aspect_ratio": width / height if height > 0 else 0,
        "total_pixels": width * height,
    }


def validate_image_dimensions(
    width: int,
    height: int,
    *,
    min_size: int = 1,
    max_size: int = 10000,
) -> None:
    """
    Validate image dimensions.

    Args:
        width: Image width
        height: Image height
        min_size: Minimum dimension
        max_size: Maximum dimension

    Raises:
        InvalidDimensionsError: If dimensions are invalid

    Example:
        >>> validate_image_dimensions(1920, 1080)
    """
    if width < min_size or height < min_size:
        raise InvalidDimensionsError(f"Dimensions too small: {width}x{height} (min: {min_size})")

    if width > max_size or height > max_size:
        raise InvalidDimensionsError(f"Dimensions too large: {width}x{height} (max: {max_size})")

    if width * height > max_size**2:
        raise InvalidDimensionsError(
            f"Total pixels too large: {width * height} (max: {max_size**2})"
        )


def calculate_aspect_ratio(width: int, height: int) -> float:
    """
    Calculate aspect ratio.

    Args:
        width: Image width
        height: Image height

    Returns:
        Aspect ratio (width / height)

    Example:
        >>> ratio = calculate_aspect_ratio(1920, 1080)  # Returns ~1.778
    """
    if height == 0:
        raise InvalidDimensionsError("Height cannot be zero")

    return width / height


def preserve_aspect_ratio(
    current_size: Dimensions,
    *,
    target_width: int | None = None,
    target_height: int | None = None,
) -> Dimensions:
    """
    Calculate new dimensions preserving aspect ratio.

    Provide either target_width or target_height (not both).

    Args:
        current_size: Current (width, height)
        target_width: Target width (height will be calculated)
        target_height: Target height (width will be calculated)

    Returns:
        New (width, height)

    Raises:
        ValueError: If both or neither target is provided

    Example:
        >>> new_size = preserve_aspect_ratio((1920, 1080), target_width=1024)
        >>> # Returns (1024, 576)
    """
    curr_w, curr_h = current_size

    if target_width is not None and target_height is not None:
        raise ValueError("Provide either target_width or target_height, not both")

    if target_width is None and target_height is None:
        raise ValueError("Must provide either target_width or target_height")

    aspect_ratio = calculate_aspect_ratio(curr_w, curr_h)

    if target_width is not None:
        new_w = target_width
        new_h = int(new_w / aspect_ratio)
    else:
        new_h: int = target_height  # type: ignore
        new_w = int(new_h * aspect_ratio)

    return (new_w, new_h)
