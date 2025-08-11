import logging
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)


class BaseParser(ABC):
    """Base class for all document parsers in the system."""

    def __init__(self, supported_extensions=None, parser_name=None):
        """Initialize the base parser."""
        self.supported_extensions = supported_extensions or []
        self.parser_name = parser_name or self.__class__.__name__

    @abstractmethod
    def parse(self, file_path: str, permission_groups: Optional[list] = None) -> Dict[str, Any]:
        """Parse a document and return standardized output."""
        pass

    def can_parse(self, file_path: str) -> bool:
        """Check if this parser can handle the given file."""
        if not self.supported_extensions:
            return True
        
        file_ext = Path(file_path).suffix.lower()
        return file_ext in self.supported_extensions

    def validate_file(self, file_path: str) -> bool:
        """Validate that the file exists and is accessible."""
        try:
            path = Path(file_path)
            return path.exists() and path.is_file() and path.stat().st_size > 0
        except Exception as e:
            logger.error(f"File validation failed for {file_path}: {e}")
            return False

    def get_file_info(self, file_path: str) -> Dict[str, Any]:
        """Get basic file information."""
        try:
            path = Path(file_path)
            stat = path.stat()
            return {
                "filename": path.name,
                "file_path": str(path),
                "file_size": stat.st_size,
                "file_type": path.suffix.lower(),
                "last_modified": stat.st_mtime
            }
        except Exception as e:
            logger.error(f"Failed to get file info for {file_path}: {e}")
            return {}

    def create_error_result(self, file_path: str, error_message: str) -> Dict[str, Any]:
        """Create a standardized error result."""
        return {
            "success": False,
            "error": error_message,
            "file_path": file_path,
            "parser_used": self.parser_name,
            "standardized_document": None
        }

    def log_parsing_start(self, file_path: str):
        """Log the start of parsing operation."""
        logger.info(f"Starting {self.parser_name} parsing for: {file_path}")

    def log_parsing_success(self, file_path: str, elements_count: int = 0, processing_time: float = 0.0):
        """Log successful parsing completion."""
        logger.info(f"{self.parser_name} successfully parsed {file_path} ({elements_count} elements) in {processing_time:.2f}s")

    def log_parsing_error(self, file_path: str, error: str):
        """Log parsing error."""
        logger.error(f"{self.parser_name} failed to parse {file_path}: {error}")

    def get_parser_stats(self) -> Dict[str, Any]:
        """Get parser statistics."""
        return {
            "parser_name": self.parser_name,
            "supported_extensions": self.supported_extensions,
            "parser_type": "document_parser"
        } 