"""
Validation utilities for the parsing system.
Provides functions for input validation and data integrity checks.
"""

import os
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Union
import logging

logger = logging.getLogger(__name__)

def validate_file_path(file_path: Union[str, Path]) -> bool:
    """Validate if a file path exists and is accessible."""
    try:
        path = Path(file_path) if isinstance(file_path, str) else file_path
        
        # Check if path exists
        if not path.exists():
            logger.warning(f"File path does not exist: {path}")
            return False
        
        # Check if it's a file (not directory)
        if not path.is_file():
            logger.warning(f"Path is not a file: {path}")
            return False
        
        # Check if file is readable
        if not os.access(path, os.R_OK):
            logger.warning(f"File is not readable: {path}")
            return False
        
        return True
        
    except Exception as e:
        logger.error(f"File path validation failed: {e}")
        return False

def validate_file_size(file_path: Union[str, Path], max_size_mb: int = 100) -> bool:
    """Validate if file size is within acceptable limits."""
    try:
        path = Path(file_path) if isinstance(file_path, str) else file_path
        
        if not validate_file_path(path):
            return False
        
        # Get file size in MB
        size_mb = path.stat().st_size / (1024 * 1024)
        
        if size_mb > max_size_mb:
            logger.warning(f"File size {size_mb:.2f}MB exceeds limit {max_size_mb}MB: {path}")
            return False
        
        return True
        
    except Exception as e:
        logger.error(f"File size validation failed: {e}")
        return False

def validate_file_extension(file_path: Union[str, Path], allowed_extensions: List[str]) -> bool:
    """Validate if file has an allowed extension."""
    try:
        path = Path(file_path) if isinstance(file_path, str) else file_path
        
        # Get file extension
        extension = path.suffix.lower()
        
        if extension not in allowed_extensions:
            logger.warning(f"File extension {extension} not allowed. Allowed: {allowed_extensions}")
            return False
        
        return True
        
    except Exception as e:
        logger.error(f"File extension validation failed: {e}")
        return False

def validate_text_content(text: str, min_length: int = 10, max_length: int = 1000000) -> bool:
    """Validate text content for basic quality checks."""
    try:
        if not isinstance(text, str):
            logger.warning("Text content is not a string")
            return False
        
        # Check length
        if len(text) < min_length:
            logger.warning(f"Text too short: {len(text)} characters (minimum: {min_length})")
            return False
        
        if len(text) > max_length:
            logger.warning(f"Text too long: {len(text)} characters (maximum: {max_length})")
            return False
        
        # Check for non-empty content
        if not text.strip():
            logger.warning("Text content is empty or only whitespace")
            return False
        
        return True
        
    except Exception as e:
        logger.error(f"Text content validation failed: {e}")
        return False

def validate_metadata(metadata: Dict[str, Any]) -> bool:
    """Validate metadata structure and content."""
    try:
        if not isinstance(metadata, dict):
            logger.warning("Metadata is not a dictionary")
            return False
        
        # Check for required fields
        required_fields = ['filename', 'file_size', 'created_time']
        for field in required_fields:
            if field not in metadata:
                logger.warning(f"Required metadata field missing: {field}")
                return False
        
        # Validate filename
        if not isinstance(metadata['filename'], str) or not metadata['filename'].strip():
            logger.warning("Invalid filename in metadata")
            return False
        
        # Validate file size
        if not isinstance(metadata['file_size'], (int, float)) or metadata['file_size'] <= 0:
            logger.warning("Invalid file size in metadata")
            return False
        
        # Validate created time
        if not isinstance(metadata['created_time'], str):
            logger.warning("Invalid created time in metadata")
            return False
        
        return True
        
    except Exception as e:
        logger.error(f"Metadata validation failed: {e}")
        return False

def validate_processing_result(result: Dict[str, Any]) -> bool:
    """Validate processing result structure."""
    try:
        if not isinstance(result, dict):
            logger.warning("Processing result is not a dictionary")
            return False
        
        # Check for required fields
        required_fields = ['success', 'content']
        for field in required_fields:
            if field not in result:
                logger.warning(f"Required result field missing: {field}")
                return False
        
        # Validate success field
        if not isinstance(result['success'], bool):
            logger.warning("Success field must be boolean")
            return False
        
        # Validate content field
        if not isinstance(result['content'], dict):
            logger.warning("Content field must be a dictionary")
            return False
        
        # If successful, check for text content
        if result['success'] and 'text' in result['content']:
            if not validate_text_content(result['content']['text']):
                return False
        
        return True
        
    except Exception as e:
        logger.error(f"Processing result validation failed: {e}")
        return False

def validate_config(config: Dict[str, Any]) -> bool:
    """Validate configuration structure."""
    try:
        if not isinstance(config, dict):
            logger.warning("Configuration is not a dictionary")
            return False
        
        # Check for required sections
        required_sections = ['OUTPUT_CONFIG', 'PROCESSING_CONFIG', 'LOGGING_CONFIG']
        for section in required_sections:
            if section not in config:
                logger.warning(f"Required configuration section missing: {section}")
                return False
        
        # Validate output config
        output_config = config['OUTPUT_CONFIG']
        if not isinstance(output_config, dict):
            logger.warning("OUTPUT_CONFIG must be a dictionary")
            return False
        
        # Validate processing config
        processing_config = config['PROCESSING_CONFIG']
        if not isinstance(processing_config, dict):
            logger.warning("PROCESSING_CONFIG must be a dictionary")
            return False
        
        return True
        
    except Exception as e:
        logger.error(f"Configuration validation failed: {e}")
        return False

def validate_directory_path(dir_path: Union[str, Path]) -> bool:
    """Validate if a directory path exists and is accessible."""
    try:
        path = Path(dir_path) if isinstance(dir_path, str) else dir_path
        
        # Check if path exists
        if not path.exists():
            logger.warning(f"Directory path does not exist: {path}")
            return False
        
        # Check if it's a directory
        if not path.is_dir():
            logger.warning(f"Path is not a directory: {path}")
            return False
        
        # Check if directory is accessible
        if not os.access(path, os.R_OK):
            logger.warning(f"Directory is not accessible: {path}")
            return False
        
        return True
        
    except Exception as e:
        logger.error(f"Directory path validation failed: {e}")
        return False

def validate_url(url: str) -> bool:
    """Validate URL format."""
    try:
        if not isinstance(url, str):
            return False
        
        # Basic URL pattern
        url_pattern = re.compile(
            r'^https?://'  # http:// or https://
            r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain...
            r'localhost|'  # localhost...
            r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # ...or ip
            r'(?::\d+)?'  # optional port
            r'(?:/?|[/?]\S+)$', re.IGNORECASE)
        
        return bool(url_pattern.match(url))
        
    except Exception as e:
        logger.error(f"URL validation failed: {e}")
        return False

def validate_email(email: str) -> bool:
    """Validate email format."""
    try:
        if not isinstance(email, str):
            return False
        
        # Basic email pattern
        email_pattern = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')
        
        return bool(email_pattern.match(email))
        
    except Exception as e:
        logger.error(f"Email validation failed: {e}")
        return False

def validate_numeric_range(value: Union[int, float], min_value: Optional[Union[int, float]] = None, 
                          max_value: Optional[Union[int, float]] = None) -> bool:
    """Validate if a numeric value is within specified range."""
    try:
        if not isinstance(value, (int, float)):
            logger.warning("Value must be numeric")
            return False
        
        # Check minimum value
        if min_value is not None and value < min_value:
            logger.warning(f"Value {value} is below minimum {min_value}")
            return False
        
        # Check maximum value
        if max_value is not None and value > max_value:
            logger.warning(f"Value {value} is above maximum {max_value}")
            return False
        
        return True
        
    except Exception as e:
        logger.error(f"Numeric range validation failed: {e}")
        return False

def validate_list_content(items: List[Any], min_items: int = 0, max_items: Optional[int] = None) -> bool:
    """Validate list content and size."""
    try:
        if not isinstance(items, list):
            logger.warning("Items must be a list")
            return False
        
        # Check minimum items
        if len(items) < min_items:
            logger.warning(f"List has {len(items)} items, minimum required: {min_items}")
            return False
        
        # Check maximum items
        if max_items is not None and len(items) > max_items:
            logger.warning(f"List has {len(items)} items, maximum allowed: {max_items}")
            return False
        
        return True
        
    except Exception as e:
        logger.error(f"List content validation failed: {e}")
        return False
