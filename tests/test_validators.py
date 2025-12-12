"""
Unit tests for validation utilities.

Tests cover:
- Path validation (existence, permissions, directories)
- Image path and format validation
- Parameter validation (ranges, choices, types)
- Settings validation
- Non-raising validator functions
"""

from pathlib import Path

import pytest
from imagenormaliser.utils.validators import (
    FormatValidationError,
    ParameterValidationError,
    PathValidationError,
    is_valid_image_path,
    is_valid_path,
    is_valid_range,
    sanitize_path,
    validate_batch_size,
    validate_choice,
    validate_device,
    validate_dimensions,
    validate_directory,
    validate_file_extension,
    validate_hd_strategy,
    validate_image_format,
    validate_image_path,
    validate_inpaint_model,
    validate_log_format,
    validate_log_level,
    validate_num_workers,
    validate_output_format,
    validate_output_path,
    validate_path_exists,
    validate_percentage,
    validate_positive_int,
    validate_quality,
    validate_range,
    validate_readable_path,
    validate_settings_dict,
    validate_writable_path,
)

# Fixtures


@pytest.fixture
def temp_file(tmp_path: Path) -> Path:
    """Create a temporary file."""
    file_path = tmp_path / "test.txt"
    file_path.write_text("test content")
    return file_path


@pytest.fixture
def temp_image(tmp_path: Path) -> Path:
    """Create a temporary image file."""
    from PIL import Image

    img_path = tmp_path / "test.jpg"
    img = Image.new("RGB", (100, 100), color=(255, 0, 0))  # pyright: ignore[reportArgumentType]
    img.save(img_path)
    return img_path


@pytest.fixture
def temp_dir(tmp_path: Path) -> Path:
    """Create a temporary directory."""
    dir_path = tmp_path / "testdir"
    dir_path.mkdir()
    return dir_path


@pytest.fixture
def readonly_file(tmp_path: Path) -> Path:
    """Create a read-only file."""
    import os
    import stat

    file_path = tmp_path / "readonly.txt"
    file_path.write_text("readonly content")
    # Make read-only
    os.chmod(file_path, stat.S_IRUSR | stat.S_IRGRP | stat.S_IROTH)
    return file_path


# Tests for validate_path_exists


def test_validate_path_exists_valid_file(temp_file: Path) -> None:
    """Test validation of existing file."""
    result = validate_path_exists(temp_file)
    assert result == temp_file


def test_validate_path_exists_valid_dir(temp_dir: Path) -> None:
    """Test validation of existing directory."""
    result = validate_path_exists(temp_dir)
    assert result == temp_dir


def test_validate_path_exists_nonexistent() -> None:
    """Test validation fails for nonexistent path."""
    with pytest.raises(PathValidationError, match="does not exist"):
        validate_path_exists("nonexistent.txt")


def test_validate_path_exists_must_be_file(temp_file: Path, temp_dir: Path) -> None:
    """Test must_be_file constraint."""
    # Valid file
    validate_path_exists(temp_file, must_be_file=True)

    # Directory should fail
    with pytest.raises(PathValidationError, match="not a file"):
        validate_path_exists(temp_dir, must_be_file=True)


def test_validate_path_exists_must_be_dir(temp_file: Path, temp_dir: Path) -> None:
    """Test must_be_dir constraint."""
    # Valid directory
    validate_path_exists(temp_dir, must_be_dir=True)

    # File should fail
    with pytest.raises(PathValidationError, match="not a directory"):
        validate_path_exists(temp_file, must_be_dir=True)


# Tests for validate_readable_path


def test_validate_readable_path_valid(temp_file: Path) -> None:
    """Test validation of readable path."""
    result = validate_readable_path(temp_file)
    assert result == temp_file


def test_validate_readable_path_nonexistent() -> None:
    """Test validation fails for nonexistent path."""
    with pytest.raises(PathValidationError):
        validate_readable_path("nonexistent.txt")


# Tests for validate_writable_path


def test_validate_writable_path_existing(temp_file: Path) -> None:
    """Test validation of existing writable path."""
    result = validate_writable_path(temp_file)
    assert result == temp_file


def test_validate_writable_path_new_file(tmp_path: Path) -> None:
    """Test validation of new file in existing directory."""
    new_file = tmp_path / "newfile.txt"
    result = validate_writable_path(new_file)
    assert result == new_file


def test_validate_writable_path_create_parents(tmp_path: Path) -> None:
    """Test creating parent directories."""
    nested_file = tmp_path / "a" / "b" / "c" / "file.txt"
    result = validate_writable_path(nested_file, create_parents=True)
    assert result == nested_file
    assert nested_file.parent.exists()


def test_validate_writable_path_no_create_parents(tmp_path: Path) -> None:
    """Test error when parent doesn't exist and create_parents=False."""
    nested_file = tmp_path / "nonexistent" / "file.txt"
    with pytest.raises(PathValidationError, match="does not exist"):
        validate_writable_path(nested_file, create_parents=False)


# Tests for validate_directory


def test_validate_directory_existing(temp_dir: Path) -> None:
    """Test validation of existing directory."""
    result = validate_directory(temp_dir)
    assert result == temp_dir


def test_validate_directory_create_if_missing(tmp_path: Path) -> None:
    """Test creating directory if missing."""
    new_dir = tmp_path / "newdir"
    result = validate_directory(new_dir, create_if_missing=True)
    assert result == new_dir
    assert new_dir.exists()
    assert new_dir.is_dir()


def test_validate_directory_not_a_directory(temp_file: Path) -> None:
    """Test error when path exists but is not a directory."""
    with pytest.raises(PathValidationError, match="not a directory"):
        validate_directory(temp_file)


def test_validate_directory_must_exist(tmp_path: Path) -> None:
    """Test error when directory doesn't exist and must_exist=True."""
    nonexistent = tmp_path / "nonexistent"
    with pytest.raises(PathValidationError, match="does not exist"):
        validate_directory(nonexistent, must_exist=True, create_if_missing=False)


# Tests for validate_file_extension


@pytest.mark.parametrize(
    "filename,extensions,expected",
    [
        ("file.txt", {"txt", "md"}, True),
        ("file.TXT", {"txt", "md"}, True),  # Case insensitive by default
        ("file.jpg", {"jpg", "jpeg", "png"}, True),
        ("file.unknown", {"txt", "md"}, False),
    ],
)
def test_validate_file_extension(
    filename: str, extensions: set[str], expected: bool, tmp_path: Path
) -> None:
    """Test file extension validation."""
    file_path = tmp_path / filename

    if expected:
        result = validate_file_extension(file_path, extensions)
        assert result == file_path
    else:
        with pytest.raises(PathValidationError, match="Invalid file extension"):
            validate_file_extension(file_path, extensions)


def test_validate_file_extension_case_sensitive(tmp_path: Path) -> None:
    """Test case-sensitive extension validation."""
    file_path = tmp_path / "file.TXT"

    # Should fail with case_sensitive=True
    with pytest.raises(PathValidationError):
        validate_file_extension(file_path, {"txt"}, case_sensitive=True)

    # Should pass with case_sensitive=False
    validate_file_extension(file_path, {"txt"}, case_sensitive=False)


# Tests for sanitize_path


def test_sanitize_path_basic(tmp_path: Path) -> None:
    """Test basic path sanitization."""
    path = tmp_path / "file.txt"
    result = sanitize_path(path, resolve=False)
    assert isinstance(result, Path)


def test_sanitize_path_resolve(tmp_path: Path) -> None:
    """Test path resolution."""
    path = tmp_path / "subdir" / ".." / "file.txt"
    result = sanitize_path(path, resolve=True)
    assert result.is_absolute()
    assert ".." not in str(result)


def test_sanitize_path_expanduser() -> None:
    """Test user home directory expansion."""
    result = sanitize_path("~/file.txt", resolve=False)
    assert "~" not in str(result)


# Tests for validate_image_format


@pytest.mark.parametrize(
    "format_str,expected",
    [
        ("png", "png"),
        ("PNG", "png"),
        ("jpg", "jpg"),
        ("jpeg", "jpg"),  # Normalized
        ("JPEG", "jpg"),
        ("webp", "webp"),
    ],
)
def test_validate_image_format_valid(format_str: str, expected: str) -> None:
    """Test valid image format validation."""
    result = validate_image_format(format_str)
    assert result == expected


def test_validate_image_format_invalid() -> None:
    """Test invalid image format."""
    with pytest.raises(FormatValidationError, match="Unsupported image format"):
        validate_image_format("xyz")


# Tests for validate_image_path


def test_validate_image_path_valid(temp_image: Path) -> None:
    """Test validation of valid image path."""
    result = validate_image_path(temp_image)
    assert result == temp_image


def test_validate_image_path_must_exist(tmp_path: Path) -> None:
    """Test validation with must_exist=True."""
    nonexistent = tmp_path / "nonexistent.jpg"
    with pytest.raises(PathValidationError):
        validate_image_path(nonexistent, must_exist=True)


def test_validate_image_path_no_exist_check(tmp_path: Path) -> None:
    """Test validation with must_exist=False."""
    nonexistent = tmp_path / "nonexistent.jpg"
    result = validate_image_path(nonexistent, must_exist=False)
    assert result == nonexistent


def test_validate_image_path_invalid_format(tmp_path: Path) -> None:
    """Test validation with invalid format."""
    bad_file = tmp_path / "file.txt"
    bad_file.write_text("test")

    with pytest.raises(PathValidationError, match="Invalid file extension"):
        validate_image_path(bad_file, check_format=True)


# Tests for validate_output_path


def test_validate_output_path_new_file(tmp_path: Path) -> None:
    """Test validation of new output file."""
    output = tmp_path / "output.png"
    result = validate_output_path(output)
    assert result == output


def test_validate_output_path_create_parents(tmp_path: Path) -> None:
    """Test creating parent directories for output."""
    output = tmp_path / "nested" / "output.png"
    result = validate_output_path(output, create_parents=True)
    assert result == output
    assert output.parent.exists()


def test_validate_output_path_invalid_format(tmp_path: Path) -> None:
    """Test validation with unsupported output format."""
    output = tmp_path / "output.bmp"
    with pytest.raises(PathValidationError, match="Invalid file extension"):
        validate_output_path(output, check_format=True)


# Tests for validate_range


@pytest.mark.parametrize(
    "value,min_val,max_val,expected",
    [
        (5, 0, 10, 5),
        (0, 0, 10, 0),
        (10, 0, 10, 10),
        (5.5, 0.0, 10.0, 5.5),
    ],
)
def test_validate_range_valid(
    value: int | float, min_val: int | float, max_val: int | float, expected: int | float
) -> None:
    """Test valid range validation."""
    result = validate_range(value, min_val, max_val)
    assert result == expected


@pytest.mark.parametrize(
    "value,min_val,max_val",
    [
        (-1, 0, 10),  # Below minimum
        (11, 0, 10),  # Above maximum
        (0, 1, 10),  # Below minimum (exclusive)
    ],
)
def test_validate_range_invalid(
    value: int | float, min_val: int | float, max_val: int | float
) -> None:
    """Test invalid range validation."""
    with pytest.raises(ParameterValidationError):
        validate_range(value, min_val, max_val)


def test_validate_range_inclusive_exclusive() -> None:
    """Test inclusive/exclusive boundaries."""
    # Inclusive minimum
    validate_range(5, 5, 10, inclusive_min=True)

    # Exclusive minimum
    with pytest.raises(ParameterValidationError):
        validate_range(5, 5, 10, inclusive_min=False)

    # Inclusive maximum
    validate_range(10, 5, 10, inclusive_max=True)

    # Exclusive maximum
    with pytest.raises(ParameterValidationError):
        validate_range(10, 5, 10, inclusive_max=False)


# Tests for validate_positive_int


def test_validate_positive_int_valid() -> None:
    """Test valid positive integer."""
    assert validate_positive_int(5) == 5
    assert validate_positive_int(1) == 1


def test_validate_positive_int_zero_not_allowed() -> None:
    """Test that zero fails by default."""
    with pytest.raises(ParameterValidationError):
        validate_positive_int(0)


def test_validate_positive_int_zero_allowed() -> None:
    """Test that zero passes with allow_zero=True."""
    assert validate_positive_int(0, allow_zero=True) == 0


def test_validate_positive_int_negative() -> None:
    """Test that negative fails."""
    with pytest.raises(ParameterValidationError):
        validate_positive_int(-5)


# Tests for validate_percentage


@pytest.mark.parametrize("value", [0, 50, 100, 75.5])
def test_validate_percentage_valid(value: int | float) -> None:
    """Test valid percentage."""
    result = validate_percentage(value)
    assert result == value


@pytest.mark.parametrize("value", [-1, 101, 150])
def test_validate_percentage_invalid(value: int | float) -> None:
    """Test invalid percentage."""
    with pytest.raises(ParameterValidationError):
        validate_percentage(value)


# Tests for validate_choice


def test_validate_choice_valid() -> None:
    """Test valid choice."""
    choices = {"apple", "banana", "orange"}
    result = validate_choice("apple", choices)
    assert result == "apple"


def test_validate_choice_case_insensitive() -> None:
    """Test case-insensitive choice."""
    choices = {"apple", "banana"}
    result = validate_choice("APPLE", choices, case_sensitive=False)
    assert result == "apple"


def test_validate_choice_invalid() -> None:
    """Test invalid choice."""
    choices = {"apple", "banana"}
    with pytest.raises(ParameterValidationError, match="Invalid"):
        validate_choice("grape", choices)


# Tests for specific validators


def test_validate_device() -> None:
    """Test device validation."""
    assert validate_device("cpu") == "cpu"
    assert validate_device("CPU") == "cpu"
    assert validate_device("cuda") == "cuda"

    with pytest.raises(ParameterValidationError):
        validate_device("invalid")


def test_validate_log_level() -> None:
    """Test log level validation."""
    assert validate_log_level("info") == "INFO"
    assert validate_log_level("DEBUG") == "DEBUG"

    with pytest.raises(ParameterValidationError):
        validate_log_level("INVALID")


def test_validate_log_format() -> None:
    """Test log format validation."""
    assert validate_log_format("json") == "json"
    assert validate_log_format("JSON") == "json"

    with pytest.raises(ParameterValidationError):
        validate_log_format("xml")


def test_validate_output_format() -> None:
    """Test output format validation."""
    assert validate_output_format("png") == "png"
    assert validate_output_format("jpeg") == "jpg"  # Normalized

    with pytest.raises(ParameterValidationError):
        validate_output_format("bmp")  # Not in output formats


def test_validate_inpaint_model() -> None:
    """Test inpaint model validation."""
    assert validate_inpaint_model("lama") == "lama"
    assert validate_inpaint_model("LAMA") == "lama"

    with pytest.raises(ParameterValidationError):
        validate_inpaint_model("invalid_model")


def test_validate_hd_strategy() -> None:
    """Test HD strategy validation."""
    assert validate_hd_strategy("resize") == "resize"
    assert validate_hd_strategy("CROP") == "crop"

    with pytest.raises(ParameterValidationError):
        validate_hd_strategy("invalid")


def test_validate_quality() -> None:
    """Test quality validation."""
    assert validate_quality(95) == 95
    assert validate_quality(100) == 100

    with pytest.raises(ParameterValidationError):
        validate_quality(150)


def test_validate_dimensions() -> None:
    """Test dimensions validation."""
    w, h = validate_dimensions(1920, 1080)
    assert (w, h) == (1920, 1080)

    # Too small
    with pytest.raises(ParameterValidationError):
        validate_dimensions(0, 100)

    # Too large
    with pytest.raises(ParameterValidationError):
        validate_dimensions(20000, 20000)


def test_validate_batch_size() -> None:
    """Test batch size validation."""
    assert validate_batch_size(4) == 4

    with pytest.raises(ParameterValidationError):
        validate_batch_size(0)


def test_validate_num_workers() -> None:
    """Test num workers validation."""
    assert validate_num_workers(4) == 4
    assert validate_num_workers(0) == 0  # Zero allowed

    with pytest.raises(ParameterValidationError):
        validate_num_workers(-1)


# Tests for validate_settings_dict


def test_validate_settings_dict_valid() -> None:
    """Test validation of valid settings dictionary."""
    settings = {
        "log_level": "INFO",
        "log_format": "json",
        "inpaint_model": "lama",
        "inpaint_device": "cpu",
        "default_width": 1024,
        "default_height": 768,
        "batch_size": 1,
        "num_workers": 4,
        "output_quality": 95,
        "output_format": "png",
    }

    result = validate_settings_dict(settings)

    assert result["log_level"] == "INFO"
    assert result["log_format"] == "json"
    assert result["inpaint_model"] == "lama"
    assert result["inpaint_device"] == "cpu"
    assert result["default_width"] == 1024
    assert result["default_height"] == 768
    assert result["batch_size"] == 1
    assert result["num_workers"] == 4
    assert result["output_quality"] == 95
    assert result["output_format"] == "png"


def test_validate_settings_dict_partial() -> None:
    """Test validation of partial settings dictionary."""
    settings = {
        "log_level": "DEBUG",
        "inpaint_device": "cuda",
    }

    result = validate_settings_dict(settings)

    assert result["log_level"] == "DEBUG"
    assert result["inpaint_device"] == "cuda"


def test_validate_settings_dict_invalid() -> None:
    """Test validation fails for invalid settings."""
    settings = {
        "log_level": "INVALID",
    }

    with pytest.raises(ParameterValidationError):
        validate_settings_dict(settings)


def test_validate_settings_dict_preserves_other_keys() -> None:
    """Test that other keys are preserved."""
    settings = {
        "log_level": "INFO",
        "custom_key": "custom_value",
    }

    result = validate_settings_dict(settings)

    assert result["log_level"] == "INFO"
    assert result["custom_key"] == "custom_value"


# Tests for non-raising validators


def test_is_valid_path(temp_file: Path) -> None:
    """Test is_valid_path helper."""
    # Valid path
    is_valid, error = is_valid_path(temp_file)
    assert is_valid
    assert error is None

    # Invalid path
    is_valid, error = is_valid_path("nonexistent.txt")
    assert not is_valid
    assert error is not None


def test_is_valid_image_path(temp_image: Path) -> None:
    """Test is_valid_image_path helper."""
    # Valid image
    is_valid, error = is_valid_image_path(temp_image)
    assert is_valid
    assert error is None

    # Invalid image
    is_valid, error = is_valid_image_path("nonexistent.jpg")
    assert not is_valid
    assert error is not None


def test_is_valid_range() -> None:
    """Test is_valid_range helper."""
    # Valid range
    is_valid, error = is_valid_range(50, 0, 100)
    assert is_valid
    assert error is None

    # Invalid range
    is_valid, error = is_valid_range(150, 0, 100)
    assert not is_valid
    assert error is not None


# Integration tests


def test_full_path_validation_workflow(tmp_path: Path) -> None:
    """Test complete path validation workflow."""
    # Create input image
    input_path = tmp_path / "input.jpg"
    from PIL import Image

    img = Image.new("RGB", (800, 600))
    img.save(input_path)

    # Validate input
    validated_input = validate_image_path(input_path)
    assert validated_input.exists()

    # Validate output path
    output_path = tmp_path / "output" / "result.png"
    validated_output = validate_output_path(output_path, create_parents=True)
    assert validated_output.parent.exists()


def test_settings_validation_integration() -> None:
    """Test complete settings validation."""
    settings = {
        "log_level": "info",
        "inpaint_model": "LAMA",
        "inpaint_device": "CPU",
        "default_width": 1920,
        "default_height": 1080,
        "output_format": "jpeg",
    }

    validated = validate_settings_dict(settings)

    # Check normalization
    assert validated["log_level"] == "INFO"
    assert validated["inpaint_model"] == "lama"
    assert validated["inpaint_device"] == "cpu"
    assert validated["output_format"] == "jpg"  # jpeg -> jpg
