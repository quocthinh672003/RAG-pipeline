"""
Unstructured.io Parser for advanced document layout analysis.
Provides intelligent content extraction with layout preservation.
Outputs standardized JSON format following the proposed structure.
"""

import logging
from pathlib import Path
from typing import Dict, Any, List, Optional, Union
from .base_parser import BaseParser
from ..core.json_schema import (
    ElementMetadata, DocumentElement, create_standardized_document,
    ElementCoordinates, generate_element_id
)
from ..config.settings import PARSING_CONFIG
import time

logger = logging.getLogger(__name__)

try:
    from unstructured.partition.auto import partition
    from unstructured.documents.elements import (
        Title, NarrativeText, Table, Image, Formula, 
        ListItem, Address, PageBreak
    )
    UNSTRUCTURED_AVAILABLE = True
except ImportError:
    UNSTRUCTURED_AVAILABLE = False
    logger.warning("Unstructured.io not available. Install with: pip install unstructured")


class UnstructuredParser(BaseParser):
    """Unstructured.io parser for advanced document analysis."""

    def __init__(self):
        super().__init__(supported_extensions=['.pdf', '.docx', '.xlsx', '.txt', '.html'], parser_name="UnstructuredParser")
        self.max_file_size_mb = PARSING_CONFIG.get("max_file_size_mb", 100)
        self.extract_metadata = PARSING_CONFIG.get("extract_metadata", True)
        self.include_page_breaks = PARSING_CONFIG.get("include_page_breaks", True)
        self.strategy = PARSING_CONFIG.get("unstructured_strategy", "fast")
        
        if not UNSTRUCTURED_AVAILABLE:
            logger.error("Unstructured.io not available. Parser will not work.")
        
        logger.info("Unstructured Parser initialized")

    def parse(self, file_path: Path, permission_groups: List[str] = None) -> Dict[str, Any]:
        """Parse document using Unstructured.io and return standardized JSON format."""
        if not UNSTRUCTURED_AVAILABLE:
            raise ImportError("Unstructured.io not available. Install with: pip install unstructured")

        # Convert string to Path if needed
        if isinstance(file_path, str):
            file_path = Path(file_path)

        if not self.validate_file(file_path):
            raise ValueError(f"Invalid file: {file_path}")

        try:
            logger.info(f"Parsing with Unstructured.io: {file_path.name}")
            start_time = time.time()
            
            # Parse document
            elements = partition(
                filename=str(file_path),
                strategy=self.strategy,
                include_page_breaks=self.include_page_breaks
            )
            
            # Process elements into DocumentElement objects
            document_elements = self._process_elements(elements)
            
            # Create standardized document
            processing_time = time.time() - start_time
            standardized_doc = create_standardized_document(
                filename=file_path.name,
                file_path=str(file_path),
                elements=document_elements,
                permission_groups=permission_groups,
                language="vi"
            )
            
            # Convert to dict for compatibility
            result = standardized_doc.to_dict()
            result["success"] = True
            result["processing_time"] = processing_time
            
            logger.info(f"Successfully parsed: {file_path.name}")
            return result

        except Exception as e:
            logger.error(f"Unstructured parsing failed for {file_path}: {e}")
            raise

    def _process_elements(self, elements) -> List[DocumentElement]:
        """Process unstructured elements into DocumentElement objects."""
        document_elements = []
        
        for i, element in enumerate(elements):
            # Create ElementCoordinates
            coordinates = self._get_coordinates(element)
            
            # Create ElementMetadata
            metadata = ElementMetadata(
                page_number=self._get_page_number(element),
                coordinates=coordinates,
                language="vi",  # Default to Vietnamese
                font_size=self._get_font_size(element),
                font_weight=self._get_font_weight(element)
            )
            
            # Create DocumentElement
            document_element = DocumentElement(
                element_id=generate_element_id(),
                type=self._get_element_type(element),
                content=self._get_element_content(element),
                metadata=metadata
            )
            
            document_elements.append(document_element)
        
        return document_elements

    def _get_page_number(self, element) -> int:
        """Get page number from element."""
        if hasattr(element, 'metadata') and 'page_number' in element.metadata:
            return element.metadata['page_number']
        return 1  # Default to page 1

    def _get_coordinates(self, element) -> ElementCoordinates:
        """Get coordinates from element."""
        if hasattr(element, 'metadata') and 'coordinates' in element.metadata:
            coords = element.metadata['coordinates']
            # Convert from x,y,width,height to 4 corner points
            x, y, w, h = coords.get("x", 0.0), coords.get("y", 0.0), coords.get("width", 100.0), coords.get("height", 20.0)
            points = [
                [x, y],           # Top-left
                [x + w, y],       # Top-right
                [x + w, y + h],   # Bottom-right
                [x, y + h]        # Bottom-left
            ]
            return ElementCoordinates(points=points, system="UNSTRUCTURED")
        
        # Default coordinates if not available
        default_points = [[0, 0], [100, 0], [100, 20], [0, 20]]
        return ElementCoordinates(points=default_points, system="UNSTRUCTURED")

    def _get_font_size(self, element) -> Optional[float]:
        """Get font size from element if available."""
        if hasattr(element, 'metadata') and 'font_size' in element.metadata:
            return element.metadata['font_size']
        return None

    def _get_font_weight(self, element) -> Optional[str]:
        """Get font weight from element if available."""
        if hasattr(element, 'metadata') and 'font_weight' in element.metadata:
            return element.metadata['font_weight']
        return None

    def _get_element_type(self, element) -> str:
        """Get the type of unstructured element."""
        if isinstance(element, Title):
            return "Title"
        elif isinstance(element, NarrativeText):
            return "NarrativeText"
        elif isinstance(element, Table):
            return "Table"
        elif isinstance(element, Image):
            return "Image"
        elif isinstance(element, Formula):
            return "Formula"
        elif isinstance(element, ListItem):
            return "ListItem"
        elif isinstance(element, Address):
            return "NarrativeText"  # Map Address to NarrativeText
        elif isinstance(element, PageBreak):
            return "NarrativeText"  # Map PageBreak to NarrativeText
        else:
            return "NarrativeText"  # Default to NarrativeText

    def _get_element_content(self, element) -> Union[str, Dict[str, Any]]:
        """Get the content of the element, handling different types."""
        if isinstance(element, Table):
            # Convert table to structured format
            return self._convert_table_to_structured(element)
        elif isinstance(element, Image):
            # Return image description
            return f"Image: {str(element)}"
        else:
            # Return text content
            return str(element)

    def _convert_table_to_structured(self, table_element) -> Dict[str, Any]:
        """Convert unstructured table to structured format."""
        try:
            # Try to get table data from the element
            if hasattr(table_element, 'metadata') and 'text_as_html' in table_element.metadata:
                # If HTML table data is available, parse it
                return self._parse_html_table(table_element.metadata['text_as_html'])
            else:
                # Fallback to text representation
                table_text = str(table_element)
                return {
                    "headers": ["Content"],
                    "rows": [{"Content": table_text}]
                }
        except Exception as e:
            logger.warning(f"Failed to convert table to structured format: {e}")
            return {
                "headers": ["Content"],
                "rows": [{"Content": str(table_element)}]
            }

    def _parse_html_table(self, html_content: str) -> Dict[str, Any]:
        """Parse HTML table content to structured format."""
        try:
            # Simple HTML table parsing (you might want to use BeautifulSoup for more robust parsing)
            lines = html_content.split('\n')
            headers = []
            rows = []
            
            for line in lines:
                line = line.strip()
                if line.startswith('<th>') and line.endswith('</th>'):
                    # Extract header
                    header = line.replace('<th>', '').replace('</th>', '').strip()
                    headers.append(header)
                elif line.startswith('<td>') and line.endswith('</td>'):
                    # Extract cell data
                    cell = line.replace('<td>', '').replace('</td>', '').strip()
                    if headers:
                        row_data = {headers[i]: cell for i in range(min(len(headers), 1))}
                        rows.append(row_data)
            
            if not headers:
                headers = ["Content"]
            
            return {
                "headers": headers,
                "rows": rows
            }
        except Exception as e:
            logger.warning(f"Failed to parse HTML table: {e}")
            return {
                "headers": ["Content"],
                "rows": [{"Content": html_content}]
            } 