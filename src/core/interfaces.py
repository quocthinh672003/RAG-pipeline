"""
Core interfaces and abstractions for the parsing system.
Defines the contract that all components must implement.
"""

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional


@dataclass
class ElementCoordinates:
    """Coordinates of an element in a document."""
    points: List[List[float]]  # [[x1, y1], [x2, y2], [x3, y3], [x4, y4]]
    system: str  # Coordinate system (e.g., "PDF", "DOCX")


@dataclass
class ElementMetadata:
    """Metadata for a document element."""
    page_number: int
    coordinates: Optional[ElementCoordinates] = None
    language: str = "vi"
    font_size: Optional[float] = None
    font_name: Optional[str] = None
    confidence: Optional[float] = None


@dataclass
class DocumentElement:
    """A single element extracted from a document."""
    element_id: str
    type: str  # "Title", "NarrativeText", "ListItem", "Table", etc.
    content: str
    metadata: ElementMetadata
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert DocumentElement to dictionary for JSON serialization."""
        return {
            "element_id": self.element_id,
            "type": self.type,
            "content": self.content,
            "metadata": {
                "page_number": self.metadata.page_number,
                "language": self.metadata.language,
                "font_size": self.metadata.font_size,
                "font_name": self.metadata.font_name,
                "confidence": self.metadata.confidence,
                "coordinates": {
                    "points": self.metadata.coordinates.points if self.metadata.coordinates else [],
                    "system": self.metadata.coordinates.system if self.metadata.coordinates else "PDF"
                } if self.metadata.coordinates else None
            }
        }


@dataclass
class ProcessingResult:
    """Result of processing a single document."""
    file_path: Path
    status: str  # 'success', 'error', 'partial'
    processing_time: float
    content_length: int
    quality_score: float
    errors: List[str]
    warnings: List[str]
    metadata: Dict[str, Any]
    created_at: datetime


@dataclass
class QualityMetrics:
    """Quality metrics for document processing."""
    completeness_score: float
    accuracy_score: float
    consistency_score: float
    readability_score: float
    overall_score: float
    confidence_level: float 