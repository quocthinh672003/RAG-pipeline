"""
Core interfaces and abstractions for the parsing system.
Defines the contract that all components must implement.
"""

from .interfaces import (
    ProcessingResult,
    QualityMetrics
)

from .json_schema import (
    StandardizedDocument,
    DocumentMetadata,
    DocumentElement,
    ElementMetadata,
    create_standardized_document
)

__all__ = [
    # Interfaces
    "ProcessingResult",
    "QualityMetrics",
    
    # JSON Schema
    "StandardizedDocument",
    "DocumentMetadata",
    "DocumentElement", 
    "ElementMetadata",
    "create_standardized_document"
]
