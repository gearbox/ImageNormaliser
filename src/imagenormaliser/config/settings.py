from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Logging
    log_level: str = "INFO"
    log_format: str = "json"

    # IOPaint Configuration
    """
    Available models:
        lama, ldm, zits, mat, fcf, manga, cv2, sd1.5,
        anything4, realisticVision1.4, sd2, sdxl, powerpaint

    Recommended:
    `lama` - Fast and efficient (recommended)
    `ldm` - Good quality
    `sd1.5`, `sdxl` - Too large for 16GB
    """
    inpaint_model: str = "lama"
    inpaint_device: str = "cpu"  # cuda or cpu
    inpaint_hd_strategy: str = "resize"  # resize, crop, original

    # Image Processing settings
    default_width: int = 1920
    default_height: int = 1080
    max_image_size: int = 4096
    maintain_aspect_ratio: bool = True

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
