"""
Configuration management for the parsing system.
Provides centralized configuration for all components.
"""

from .settings import (
    PARSING_CONFIG,
    OUTPUT_CONFIG,
    QUALITY_CONFIG,
    PROCESSING_CONFIG,
    LOGGING_CONFIG,
    VIETNAMESE_CONFIG
)

__all__ = [
    'PARSING_CONFIG',
    'OUTPUT_CONFIG', 
    'QUALITY_CONFIG',
    'PROCESSING_CONFIG',
    'LOGGING_CONFIG',
    'VIETNAMESE_CONFIG'
] 