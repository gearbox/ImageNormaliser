"""
Unit tests for image utilities.

Tests cover:
- Image loading/saving
- Resolution calculations
- Aspect ratio preservation
- Format conversions
- Validation
"""

from pathlib import Path

import cv2
import numpy as np
import pytest
from imagenormaliser.utils.image_utils import (
    ImageFormat,
    InvalidDimensionsError,
    ResizeStrategy,
    calculate_aspect_ratio,
    calculate_resize_dimensions,
    cv2_to_pil,
    get_image_info,
    load_image,
    numpy_to_pil,
    pil_to_cv2,
    pil_to_numpy,
    preserve_aspect_ratio,
    resize_image,
    save_image,
    validate_image_dimensions,
)
from PIL import Image

# Fixtures


@pytest.fixture
def sample_rgb_image() -> Image.Image:
    """Create a sample RGB PIL image."""
    return Image.new("RGB", (800, 600), color=(255, 0, 0))


@pytest.fixture
def sample_numpy_array() -> np.ndarray:
    """Create a sample numpy array."""
    return np.random.randint(0, 255, (600, 800, 3), dtype=np.uint8)


@pytest.fixture
def temp_image_path(tmp_path: Path) -> Path:
    """Create a temporary image file."""
    img_path = tmp_path / "test_image.png"
    img = Image.new("RGB", (100, 100), color=(128, 128, 128))
    img.save(img_path)
    return img_path


# Tests for load_image


def test_load_image_as_pil(temp_image_path: Path) -> None:
    """Test loading image as PIL Image."""
    img = load_image(temp_image_path, as_numpy=False)
    assert isinstance(img, Image.Image)
    assert img.size == (100, 100)


def test_load_image_as_numpy(temp_image_path: Path) -> None:
    """Test loading image as numpy array."""
    arr = load_image(temp_image_path, as_numpy=True)
    assert isinstance(arr, np.ndarray)
    assert arr.shape[:2] == (100, 100)


def test_load_image_nonexistent() -> None:
    """Test loading nonexistent image raises FileNotFoundError."""
    with pytest.raises(FileNotFoundError):
        load_image("nonexistent.jpg")


def test_load_image_rgb_conversion(tmp_path: Path) -> None:
    """Test RGB conversion during load."""
    # Create grayscale image
    img_path = tmp_path / "gray.png"
    gray_img = Image.new("L", (50, 50), color=128)
    gray_img.save(img_path)

    # Load with RGB conversion
    img = load_image(img_path, as_rgb=True)
    assert img.mode == "RGB"


# Tests for save_image


def test_save_image_pil(sample_rgb_image: Image.Image, tmp_path: Path) -> None:
    """Test saving PIL image."""
    output_path = tmp_path / "output.png"
    result = save_image(sample_rgb_image, output_path)

    assert result.exists()
    assert result == output_path

    # Verify saved image
    loaded = Image.open(output_path)
    assert loaded.size == sample_rgb_image.size


def test_save_image_numpy(sample_numpy_array: np.ndarray, tmp_path: Path) -> None:
    """Test saving numpy array."""
    output_path = tmp_path / "output.jpg"
    result = save_image(sample_numpy_array, output_path, quality=90)

    assert result.exists()


def test_save_image_creates_directories(sample_rgb_image: Image.Image, tmp_path: Path) -> None:
    """Test that save_image creates parent directories."""
    output_path = tmp_path / "subdir" / "nested" / "output.png"
    result = save_image(sample_rgb_image, output_path)

    assert result.exists()
    assert output_path.parent.exists()


def test_save_image_invalid_quality(sample_rgb_image: Image.Image, tmp_path: Path) -> None:
    """Test that invalid quality raises ValueError."""
    with pytest.raises(ValueError, match="Quality must be 1-100"):
        save_image(sample_rgb_image, tmp_path / "out.jpg", quality=150)


def test_save_image_formats(sample_rgb_image: Image.Image, tmp_path: Path) -> None:
    """Test saving in different formats."""
    formats = [
        ("output.png", ImageFormat.PNG),
        ("output.jpg", ImageFormat.JPEG),
        ("output.webp", ImageFormat.WEBP),
    ]

    for filename, format in formats:
        output_path = tmp_path / filename
        save_image(sample_rgb_image, output_path, format=format)
        assert output_path.exists()


# Tests for calculate_resize_dimensions


@pytest.mark.parametrize(
    "current,target,strategy,expected",
    [
        # FIT strategy
        ((1920, 1080), (1024, 768), ResizeStrategy.FIT, (1024, 576)),
        ((800, 600), (1024, 768), ResizeStrategy.FIT, (1024, 768)),
        ((1000, 500), (800, 800), ResizeStrategy.FIT, (800, 400)),
        # EXACT strategy
        ((1920, 1080), (1024, 768), ResizeStrategy.EXACT, (1024, 768)),
        # FILL strategy
        ((1920, 1080), (1024, 1024), ResizeStrategy.FILL, (1820, 1024)),
    ],
)
def test_calculate_resize_dimensions(
    current: tuple[int, int],
    target: tuple[int, int],
    strategy: ResizeStrategy,
    expected: tuple[int, int],
) -> None:
    """Test dimension calculations for different strategies."""
    result = calculate_resize_dimensions(current, target, strategy)
    assert result == expected


def test_calculate_resize_dimensions_with_max_size() -> None:
    """Test dimension calculation with max size constraint."""
    result = calculate_resize_dimensions(
        (2000, 1500),
        (1024, 768),
        ResizeStrategy.FIT,
        max_size=512,
    )
    # Should be constrained to 512 max
    assert max(result) == 512


def test_calculate_resize_dimensions_invalid_current() -> None:
    """Test invalid current dimensions raise error."""
    with pytest.raises(InvalidDimensionsError):
        calculate_resize_dimensions((0, 100), (800, 600), ResizeStrategy.FIT)


def test_calculate_resize_dimensions_invalid_target() -> None:
    """Test invalid target dimensions raise error."""
    with pytest.raises(InvalidDimensionsError):
        calculate_resize_dimensions((800, 600), (-1, 100), ResizeStrategy.FIT)


# Tests for resize_image


def test_resize_image_pil(sample_rgb_image: Image.Image) -> None:
    """Test resizing PIL image."""
    resized = resize_image(sample_rgb_image, (400, 300), ResizeStrategy.FIT)

    assert isinstance(resized, Image.Image)
    assert resized.size == (400, 300)


def test_resize_image_numpy(sample_numpy_array: np.ndarray) -> None:
    """Test resizing numpy array."""
    resized = resize_image(sample_numpy_array, (400, 300), ResizeStrategy.FIT)

    assert isinstance(resized, np.ndarray)
    # OpenCV returns (height, width)
    assert resized.shape[:2] == (300, 400)


def test_resize_image_no_change(sample_rgb_image: Image.Image) -> None:
    """Test that resize skips when dimensions unchanged."""
    original_size = sample_rgb_image.size
    resized = resize_image(sample_rgb_image, original_size, ResizeStrategy.EXACT)

    assert resized is sample_rgb_image  # Should return same object


# Tests for format conversions


def test_pil_to_numpy(sample_rgb_image: Image.Image) -> None:
    """Test PIL to numpy conversion."""
    arr = pil_to_numpy(sample_rgb_image)

    assert isinstance(arr, np.ndarray)
    assert arr.shape == (600, 800, 3)
    assert arr.dtype == np.uint8


def test_numpy_to_pil(sample_numpy_array: np.ndarray) -> None:
    """Test numpy to PIL conversion."""
    img = numpy_to_pil(sample_numpy_array)

    assert isinstance(img, Image.Image)
    assert img.size == (800, 600)
    assert img.mode == "RGB"


def test_numpy_to_pil_grayscale() -> None:
    """Test numpy to PIL conversion for grayscale."""
    gray = np.random.randint(0, 255, (100, 100), dtype=np.uint8)
    img = numpy_to_pil(gray)

    assert img.mode == "L"


def test_numpy_to_pil_invalid_shape() -> None:
    """Test invalid numpy array shape raises error."""
    invalid = np.random.randint(0, 255, (100, 100, 5), dtype=np.uint8)

    with pytest.raises(ValueError, match="Invalid array shape"):
        numpy_to_pil(invalid)


def test_pil_to_cv2(sample_rgb_image: Image.Image) -> None:
    """Test PIL to OpenCV conversion."""
    cv_img = pil_to_cv2(sample_rgb_image)

    assert isinstance(cv_img, np.ndarray)
    assert cv_img.shape == (600, 800, 3)
    # OpenCV uses BGR, so channels should be swapped
    # We can't easily test color values, but shape should be correct


def test_cv2_to_pil(sample_numpy_array: np.ndarray) -> None:
    """Test OpenCV to PIL conversion."""
    # Simulate BGR array (OpenCV format)
    bgr = cv2.cvtColor(sample_numpy_array, cv2.COLOR_RGB2BGR)
    img = cv2_to_pil(bgr)

    assert isinstance(img, Image.Image)
    assert img.size == (800, 600)
    assert img.mode == "RGB"


# Tests for get_image_info


def test_get_image_info_pil(sample_rgb_image: Image.Image) -> None:
    """Test getting info from PIL image."""
    info = get_image_info(sample_rgb_image)

    assert info["width"] == 800
    assert info["height"] == 600
    assert info["channels"] == 3
    assert info["mode"] == "RGB"
    assert info["aspect_ratio"] == pytest.approx(800 / 600)
    assert info["total_pixels"] == 800 * 600


def test_get_image_info_numpy(sample_numpy_array: np.ndarray) -> None:
    """Test getting info from numpy array."""
    info = get_image_info(sample_numpy_array)

    assert info["width"] == 800
    assert info["height"] == 600
    assert info["channels"] == 3
    assert info["format"] == "numpy"


# Tests for validate_image_dimensions


def test_validate_image_dimensions_valid() -> None:
    """Test validation with valid dimensions."""
    # Should not raise
    validate_image_dimensions(1920, 1080)
    validate_image_dimensions(100, 100, min_size=50, max_size=2000)


def test_validate_image_dimensions_too_small() -> None:
    """Test validation with dimensions too small."""
    with pytest.raises(InvalidDimensionsError, match="too small"):
        validate_image_dimensions(50, 50, min_size=100)


def test_validate_image_dimensions_too_large() -> None:
    """Test validation with dimensions too large."""
    with pytest.raises(InvalidDimensionsError, match="too large"):
        validate_image_dimensions(5000, 5000, max_size=4000)


def test_validate_image_dimensions_too_many_pixels() -> None:
    """Test validation with too many total pixels."""
    with pytest.raises(InvalidDimensionsError, match="Dimensions too large"):
        validate_image_dimensions(4000, 4000, max_size=2000)


# Tests for calculate_aspect_ratio


def test_calculate_aspect_ratio() -> None:
    """Test aspect ratio calculation."""
    assert calculate_aspect_ratio(1920, 1080) == pytest.approx(16 / 9)
    assert calculate_aspect_ratio(1024, 768) == pytest.approx(4 / 3)
    assert calculate_aspect_ratio(1000, 1000) == 1.0


def test_calculate_aspect_ratio_zero_height() -> None:
    """Test aspect ratio with zero height raises error."""
    with pytest.raises(InvalidDimensionsError, match="Height cannot be zero"):
        calculate_aspect_ratio(100, 0)


# Tests for preserve_aspect_ratio


def test_preserve_aspect_ratio_width() -> None:
    """Test preserving aspect ratio with target width."""
    result = preserve_aspect_ratio((1920, 1080), target_width=1024)
    assert result == (1024, 576)


def test_preserve_aspect_ratio_height() -> None:
    """Test preserving aspect ratio with target height."""
    result = preserve_aspect_ratio((1920, 1080), target_height=720)
    assert result == (1280, 720)


def test_preserve_aspect_ratio_both_raises() -> None:
    """Test that providing both targets raises error."""
    with pytest.raises(ValueError, match="not both"):
        preserve_aspect_ratio((1920, 1080), target_width=1024, target_height=768)


def test_preserve_aspect_ratio_neither_raises() -> None:
    """Test that providing neither target raises error."""
    with pytest.raises(ValueError, match="Must provide either"):
        preserve_aspect_ratio((1920, 1080))


# Integration tests


def test_full_workflow_load_resize_save(temp_image_path: Path, tmp_path: Path) -> None:
    """Test complete workflow: load -> resize -> save."""
    # Load
    img = load_image(temp_image_path)

    # Resize
    resized = resize_image(img, (50, 50), ResizeStrategy.EXACT)

    # Save
    output_path = tmp_path / "resized.png"
    save_image(resized, output_path)

    # Verify
    assert output_path.exists()
    loaded = load_image(output_path)
    assert loaded.size == (50, 50)


def test_format_conversion_roundtrip(sample_rgb_image: Image.Image) -> None:
    """Test roundtrip conversion PIL -> numpy -> PIL."""
    # PIL -> numpy
    arr = pil_to_numpy(sample_rgb_image)

    # numpy -> PIL
    img = numpy_to_pil(arr)

    # Verify
    assert img.size == sample_rgb_image.size
    assert img.mode == sample_rgb_image.mode


def test_cv2_conversion_roundtrip(sample_rgb_image: Image.Image) -> None:
    """Test roundtrip conversion PIL -> CV2 -> PIL."""
    # PIL -> CV2
    cv_img = pil_to_cv2(sample_rgb_image)

    # CV2 -> PIL
    img = cv2_to_pil(cv_img)

    # Verify
    assert img.size == sample_rgb_image.size
    assert img.mode == sample_rgb_image.mode
