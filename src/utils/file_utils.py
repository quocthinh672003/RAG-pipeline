"""
File utility functions for the parsing system.
Handles file operations, directory management, and file validation.
"""

import os
import logging
from pathlib import Path
from typing import List, Optional
from ..config.settings import PARSING_CONFIG

logger = logging.getLogger(__name__)


def list_documents(directory: Path, recursive: bool = True) -> List[Path]:
    """
    List all supported documents in a directory.

    Args:
        directory: Directory to search for documents
        recursive: Whether to search subdirectories recursively

    Returns:
        List of document file paths
    """
    try:
        supported_formats = PARSING_CONFIG.get(
            "supported_formats", [".pdf", ".docx", ".txt"]
        )
        documents = []

        if recursive:
            pattern = "**/*"
        else:
            pattern = "*"

        for file_path in directory.glob(pattern):
            if file_path.is_file() and file_path.suffix.lower() in supported_formats:
                documents.append(file_path)

        logger.info(f"Found {len(documents)} documents in {directory}")
        return documents

    except Exception as e:
        logger.error(f"Error listing documents in {directory}: {e}")
        return []


def create_output_directory(base_path: Path, name: str) -> Path:
    """
    Create an output directory with the given name.

    Args:
        base_path: Base directory path
        name: Name of the output directory

    Returns:
        Path to the created directory
    """
    try:
        output_dir = base_path / name
        output_dir.mkdir(parents=True, exist_ok=True)
        logger.info(f"Created output directory: {output_dir}")
        return output_dir

    except Exception as e:
        logger.error(f"Error creating output directory {name}: {e}")
        return base_path


def get_file_extension(file_path: Path) -> str:
    """
    Get the file extension in lowercase.

    Args:
        file_path: Path to the file

    Returns:
        File extension (e.g., '.pdf', '.docx')
    """
    return file_path.suffix.lower()


def is_supported_format(file_path: Path) -> bool:
    """
    Check if a file format is supported for parsing.

    Args:
        file_path: Path to the file

    Returns:
        True if the format is supported, False otherwise
    """
    supported_formats = PARSING_CONFIG.get(
        "supported_formats", [".pdf", ".docx", ".txt"]
    )
    return get_file_extension(file_path) in supported_formats


def ensure_directory(path: Path) -> Path:
    """
    Ensure a directory exists, creating it if necessary.

    Args:
        path: Directory path to ensure

    Returns:
        Path to the directory
    """
    try:
        path.mkdir(parents=True, exist_ok=True)
        return path
    except Exception as e:
        logger.error(f"Error ensuring directory {path}: {e}")
        return path


def sanitize_filename(filename: str) -> str:
    """
    Sanitize a filename by removing invalid characters.

    Args:
        filename: Original filename

    Returns:
        Sanitized filename
    """
    import re

    # Remove or replace invalid characters
    sanitized = re.sub(r'[<>:"/\\|?*]', "_", filename)

    # Remove leading/trailing spaces and dots
    sanitized = sanitized.strip(" .")

    # Ensure filename is not empty
    if not sanitized:
        sanitized = "unnamed_file"

    return sanitized


def get_file_size_mb(file_path: Path) -> float:
    """
    Get file size in megabytes.

    Args:
        file_path: Path to the file

    Returns:
        File size in MB
    """
    try:
        size_bytes = file_path.stat().st_size
        return size_bytes / (1024 * 1024)
    except Exception as e:
        logger.error(f"Error getting file size for {file_path}: {e}")
        return 0.0


def is_file_readable(file_path: Path) -> bool:
    """
    Check if a file is readable.

    Args:
        file_path: Path to the file

    Returns:
        True if file is readable, False otherwise
    """
    try:
        return file_path.is_file() and os.access(file_path, os.R_OK)
    except Exception:
        return False


def get_relative_path(file_path: Path, base_directory: Path) -> str:
    """
    Get the relative path of a file from a base directory.

    Args:
        file_path: Path to the file
        base_directory: Base directory for relative path calculation

    Returns:
        Relative path string
    """
    try:
        return str(file_path.relative_to(base_directory))
    except ValueError:
        return str(file_path)


def find_files_by_pattern(
    directory: Path, pattern: str, recursive: bool = True
) -> List[Path]:
    """
    Find files matching a pattern in a directory.

    Args:
        directory: Directory to search
        pattern: Glob pattern to match (e.g., "*.pdf", "**/*.txt")
        recursive: Whether to search recursively

    Returns:
        List of matching file paths
    """
    try:
        if recursive and "**" not in pattern:
            pattern = f"**/{pattern}"

        files = list(directory.glob(pattern))
        return [f for f in files if f.is_file()]

    except Exception as e:
        logger.error(f"Error finding files with pattern {pattern} in {directory}: {e}")
        return []


def copy_file_with_backup(
    source: Path, destination: Path, create_backup: bool = True
) -> bool:
    """
    Copy a file to a destination, optionally creating a backup.

    Args:
        source: Source file path
        destination: Destination file path
        create_backup: Whether to create a backup if destination exists

    Returns:
        True if copy was successful, False otherwise
    """
    try:
        import shutil

        if destination.exists() and create_backup:
            backup_path = destination.with_suffix(destination.suffix + ".backup")
            shutil.copy2(destination, backup_path)
            logger.info(f"Created backup: {backup_path}")

        shutil.copy2(source, destination)
        logger.info(f"Copied {source} to {destination}")
        return True

    except Exception as e:
        logger.error(f"Error copying {source} to {destination}: {e}")
        return False


def get_file_metadata(file_path: Path) -> dict:
    """
    Get basic file metadata.

    Args:
        file_path: Path to the file

    Returns:
        Dictionary containing file metadata
    """
    try:
        stat = file_path.stat()
        return {
            "name": file_path.name,
            "size_bytes": stat.st_size,
            "size_mb": stat.st_size / (1024 * 1024),
            "created": stat.st_ctime,
            "modified": stat.st_mtime,
            "extension": get_file_extension(file_path),
            "is_readable": is_file_readable(file_path),
        }
    except Exception as e:
        logger.error(f"Error getting metadata for {file_path}: {e}")
        return {}
