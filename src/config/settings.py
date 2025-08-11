"""
Centralized configuration for the Parsing Data System.
Contains all settings for parsing, processing, validation, and output.
"""

import os
from pathlib import Path

# Base paths
BASE_DIR = Path(__file__).parent.parent.parent
DOCUMENTS_DIR = BASE_DIR / "documents"
OUTPUT_DIR = BASE_DIR / "output"
TEMP_DIR = BASE_DIR / "temp"
LOGS_DIR = BASE_DIR / "logs"

# Ensure directories exist
for directory in [DOCUMENTS_DIR, OUTPUT_DIR, TEMP_DIR, LOGS_DIR]:
    directory.mkdir(exist_ok=True)

# Parsing configuration
PARSING_CONFIG = {
    "supported_formats": ["pdf", "docx", "txt"],
    "max_file_size_mb": 100,
    "encoding": "utf-8",
    "timeout_seconds": 300,
    "retry_attempts": 3,
    "chunk_size": 8192,
    "extract_images": False,
    "extract_tables": True,
    "extract_metadata": True,
    "language_detection": True,
    "ocr_fallback": True,
    "ocr_languages": ["vie", "eng"],
    "min_confidence": 0.7,
    "max_pages": 1000,
    "parallel_processing": True,
    "max_workers": 4
}

# Output configuration
OUTPUT_CONFIG = {
    "output_format": "json",
    "include_metadata": True,
    "include_quality_metrics": True,
    "compress_output": False,
    "backup_original": True,
    "output_encoding": "utf-8"
}

# Quality configuration
QUALITY_CONFIG = {
    "min_completeness_score": 0.8,
    "min_accuracy_score": 0.85,
    "min_consistency_score": 0.75,
    "min_readability_score": 0.7,
    "min_overall_score": 0.8,
    "confidence_threshold": 0.7
}

# Processing configuration
PROCESSING_CONFIG = {
    "text_cleaning": {
        "remove_extra_spaces": True,
        "normalize_unicode": True,
        "remove_control_chars": True,
        "fix_vietnamese_chars": True,
        "normalize_whitespace": True
    },
    "similarity_analysis": {
        "algorithms": ["cosine", "jaccard", "levenshtein", "tfidf"],
        "threshold": 0.8,
        "min_text_length": 50,
        "max_comparisons": 1000
    },
    "content_enhancement": {
        "add_page_numbers": True,
        "add_section_markers": True,
        "add_table_of_contents": True,
        "add_keyword_highlights": True,
        "add_summary": True
    },
    "error_handling": {
        "continue_on_error": True,
        "log_errors": True,
        "retry_failed": True,
        "max_retries": 3
    }
}

# Logging configuration
LOGGING_CONFIG = {
    "level": "INFO",
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "file_handler": True,
    "console_handler": True,
    "log_rotation": True,
    "max_log_size_mb": 10,
    "backup_count": 5
}

# Performance configuration
PERFORMANCE_CONFIG = {
    "enable_caching": True,
    "cache_size_mb": 100,
    "enable_profiling": False,
    "memory_limit_mb": 512,
    "timeout_seconds": 300
}

# Security configuration
SECURITY_CONFIG = {
    "sanitize_inputs": True,
    "validate_file_types": True,
    "check_file_signatures": True,
    "max_file_depth": 10,
    "allowed_extensions": ["pdf", "docx", "txt", "xlsx"]
}

# Vietnamese language specific configuration
VIETNAMESE_CONFIG = {
    "enable_vietnamese_processing": True,
    "vietnamese_font_fixes": True,
    "common_errors": {
        "à": "à", "á": "á", "ả": "ả", "ã": "ã", "ạ": "ạ",
        "ă": "ă", "ằ": "ằ", "ắ": "ắ", "ẳ": "ẳ", "ẵ": "ẵ", "ặ": "ặ",
        "â": "â", "ầ": "ầ", "ấ": "ấ", "ẩ": "ẩ", "ẫ": "ẫ", "ậ": "ậ",
        "è": "è", "é": "é", "ẻ": "ẻ", "ẽ": "ẽ", "ẹ": "ẹ",
        "ê": "ê", "ề": "ề", "ế": "ế", "ể": "ể", "ễ": "ễ", "ệ": "ệ",
        "ì": "ì", "í": "í", "ỉ": "ỉ", "ĩ": "ĩ", "ị": "ị",
        "ò": "ò", "ó": "ó", "ỏ": "ỏ", "õ": "õ", "ọ": "ọ",
        "ô": "ô", "ồ": "ồ", "ố": "ố", "ổ": "ổ", "ỗ": "ỗ", "ộ": "ộ",
        "ơ": "ơ", "ờ": "ờ", "ớ": "ớ", "ở": "ở", "ỡ": "ỡ", "ợ": "ợ",
        "ù": "ù", "ú": "ú", "ủ": "ủ", "ũ": "ũ", "ụ": "ụ",
        "ư": "ư", "ừ": "ừ", "ứ": "ứ", "ử": "ử", "ữ": "ữ", "ự": "ự",
        "ỳ": "ỳ", "ý": "ý", "ỷ": "ỷ", "ỹ": "ỹ", "ỵ": "ỵ"
    }
} 