"""
ImageNormaliser - Normalises images resolution and cleans text inscriptions.

A Python package for image normalization and text removal using AI-powered inpainting.
"""

__version__ = "0.1.2"
__author__ = "ImageNormaliser Contributors"
__license__ = "MIT"

# Export main components for easy access
from imagenormaliser.config.settings import Settings

__all__ = [
    "__version__",
    "Settings",
]
