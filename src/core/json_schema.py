"""
JSON Schema definitions for standardized document output format.
Defines the structure for parsed document data following the proposed standard.
"""

from typing import Dict, Any, List, Optional, Union
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
import uuid


@dataclass
class ElementCoordinates:
    """Coordinates for document elements."""
    points: List[List[float]]  # [[x1, y1], [x2, y2], [x3, y3], [x4, y4]]
    system: str = "PDF"  # Coordinate system used
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary format."""
        return asdict(self)


@dataclass
class ElementMetadata:
    """Metadata for document elements."""
    page_number: int
    coordinates: ElementCoordinates
    parent_id: Optional[str] = None
    language: str = "vi"  # Default to Vietnamese
    font_size: Optional[float] = None
    font_weight: Optional[str] = None
    table_title: Optional[str] = None
    image_path: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary format."""
        return asdict(self)


@dataclass
class DocumentElement:
    """A single element extracted from a document."""
    element_id: str
    type: str  # "Title", "NarrativeText", "ListItem", "Table", "Image", "Formula"
    content: Union[str, Dict[str, Any]]  # Text content or structured data for tables
    metadata: ElementMetadata
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary format."""
        return asdict(self)


@dataclass
class DocumentMetadata:
    """Metadata for the entire document."""
    document_id: str
    source_filename: str
    source_path: str
    ingestion_timestamp: datetime
    permission_groups: List[str]
    file_size_mb: float
    file_type: str
    page_count: int
    language: str = "vi"
    title: Optional[str] = None
    author: Optional[str] = None
    subject: Optional[str] = None
    keywords: List[str] = None


@dataclass
class StandardizedDocument:
    """Standardized document output format following the proposed structure."""
    document_metadata: DocumentMetadata
    elements: List[DocumentElement]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary format."""
        return asdict(self)
    
    def to_json_schema(self) -> Dict[str, Any]:
        """Get JSON schema definition."""
        return {
            "type": "object",
            "properties": {
                "document_metadata": {
                    "type": "object",
                    "properties": {
                        "document_id": {"type": "string"},
                        "source_filename": {"type": "string"},
                        "source_path": {"type": "string"},
                        "ingestion_timestamp": {"type": "string", "format": "date-time"},
                        "permission_groups": {"type": "array", "items": {"type": "string"}},
                        "file_size_mb": {"type": "number"},
                        "file_type": {"type": "string"},
                        "page_count": {"type": "integer"},
                        "language": {"type": "string"},
                        "title": {"type": "string"},
                        "author": {"type": "string"},
                        "subject": {"type": "string"},
                        "keywords": {"type": "array", "items": {"type": "string"}}
                    },
                    "required": ["document_id", "source_filename", "source_path", 
                                "ingestion_timestamp", "permission_groups", "file_size_mb", 
                                "file_type", "page_count", "language"]
                },
                "elements": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "element_id": {"type": "string"},
                            "type": {"type": "string", "enum": [
                                "Title", "NarrativeText", "ListItem", "Table", "Image", "Formula"
                            ]},
                            "content": {
                                "oneOf": [
                                    {"type": "string"},
                                    {"type": "object"}
                                ]
                            },
                            "metadata": {
                                "type": "object",
                                "properties": {
                                    "page_number": {"type": "integer"},
                                    "coordinates": {
                                        "type": "object",
                                        "properties": {
                                            "points": {
                                                "type": "array",
                                                "items": {
                                                    "type": "array",
                                                    "items": {"type": "number"},
                                                    "minItems": 2,
                                                    "maxItems": 2
                                                },
                                                "minItems": 4,
                                                "maxItems": 4
                                            },
                                            "system": {"type": "string"}
                                        },
                                        "required": ["points", "system"]
                                    },
                                    "parent_id": {"type": "string"},
                                    "language": {"type": "string"},
                                    "font_size": {"type": "number"},
                                    "font_weight": {"type": "string"},
                                    "table_title": {"type": "string"},
                                    "image_path": {"type": "string"}
                                },
                                "required": ["page_number", "coordinates", "language"]
                            }
                        },
                        "required": ["element_id", "type", "content", "metadata"]
                    }
                }
            },
            "required": ["document_metadata", "elements"]
        }


def generate_document_id() -> str:
    """Generate a unique document ID."""
    return f"doc_{uuid.uuid4().hex[:8]}"


def generate_element_id() -> str:
    """Generate a unique element ID."""
    return f"elem_{uuid.uuid4().hex[:8]}"


def create_standardized_document(
    filename: str,
    file_path: str,
    elements: List[DocumentElement],
    permission_groups: List[str] = None,
    language: str = "vi"
) -> StandardizedDocument:
    """Create a standardized document from parsed data."""
    
    # Set default permission groups if none provided
    if permission_groups is None:
        permission_groups = ["default_access"]
    
    # Create document metadata
    file_path_obj = Path(file_path)
    file_size_mb = file_path_obj.stat().st_size / (1024 * 1024)
    
    metadata = DocumentMetadata(
        document_id=generate_document_id(),
        source_filename=filename,
        source_path=str(file_path),
        ingestion_timestamp=datetime.now(),
        permission_groups=permission_groups,
        file_size_mb=file_size_mb,
        file_type=file_path_obj.suffix.lower().lstrip('.'),
        page_count=max([elem.metadata.page_number for elem in elements], default=1),
        language=language
    )
    
    return StandardizedDocument(
        document_metadata=metadata,
        elements=elements
    ) 