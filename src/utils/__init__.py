"""
Utility functions for the parsing system.
Provides common functionality for file operations, text processing, and validation.
"""

from .file_utils import (
    list_documents,
    create_output_directory,
    get_file_extension,
    is_supported_format,
)

from .text_utils import (
    generate_element_id,
    clean_text,
    split_text_into_chunks,
    detect_language,
    extract_structured_content,
    calculate_text_quality,
    merge_similar_chunks,
    calculate_text_similarity,
    merge_text_chunks,
    extract_keywords,
)

from .validation_utils import (
    validate_file_path,
    validate_text_content,
    validate_metadata,
)

__all__ = [
    # File utilities
    "list_documents",
    "create_output_directory",
    "get_file_extension",
    "is_supported_format",
    # Text utilities
    "generate_element_id",
    "clean_text",
    "split_text_into_chunks",
    "detect_language",
    "extract_structured_content",
    "calculate_text_quality",
    "merge_similar_chunks",
    "calculate_text_similarity",
    "merge_text_chunks",
    "extract_keywords",
    # Validation utilities
    "validate_file_path",
    "validate_text_content",
    "validate_metadata",
]
