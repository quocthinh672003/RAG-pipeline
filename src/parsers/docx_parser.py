"""
DOCX Parser using python-docx for Word document extraction.
Provides comprehensive text, structure, and metadata extraction from .docx files.
Outputs standardized JSON format following the proposed structure.
"""

import logging
import re
from pathlib import Path
from typing import Dict, Any, List, Optional
from docx import Document
from docx.shared import Inches
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from .base_parser import BaseParser
from ..core.json_schema import (
    ElementMetadata, DocumentElement, create_standardized_document,
    ElementCoordinates, generate_element_id
)
from ..config.settings import PARSING_CONFIG

logger = logging.getLogger(__name__)


class DOCXParser(BaseParser):
    """DOCX parser for Word documents with comprehensive extraction."""

    def __init__(self):
        super().__init__(supported_extensions=['.docx'], parser_name="DOCXParser")
        self.max_file_size_mb = PARSING_CONFIG.get("max_file_size_mb", 100)
        self.extract_metadata = PARSING_CONFIG.get("extract_metadata", True)
        logger.info("DOCX Parser initialized")

    def parse(self, file_path: Path, permission_groups: List[str] = None) -> Dict[str, Any]:
        """Parse DOCX document and return standardized JSON format."""
        # Convert string to Path if needed
        if isinstance(file_path, str):
            file_path = Path(file_path)

        if not self.validate_file(file_path):
            raise ValueError(f"Invalid DOCX file: {file_path}")

        try:
            logger.info(f"Parsing DOCX: {file_path.name}")
            
            # Load document
            doc = Document(file_path)
            
            # Extract all elements comprehensively
            elements = self._extract_all_elements(doc)
            
            # Create standardized document
            standardized_doc = create_standardized_document(
                filename=file_path.name,
                file_path=str(file_path),
                elements=elements,
                permission_groups=permission_groups,
                language="vi"
            )
            
            # Return format that main.py expects
            return {
                "success": True,
                "file_path": str(file_path),
                "parser_used": self.parser_name,
                "processing_time": 0.0,
                "standardized_document": standardized_doc,
                "elements_count": len(elements)
            }

        except Exception as e:
            logger.error(f"DOCX parsing failed for {file_path}: {e}")
            raise

    def _extract_all_elements(self, doc: Document) -> List[DocumentElement]:
        """Extract all document elements comprehensively."""
        elements = []
        element_index = 0
        
        # Extract paragraphs with enhanced processing
        for i, paragraph in enumerate(doc.paragraphs):
            if paragraph.text.strip():
                # Process paragraph text with runs
                paragraph_elements = self._process_paragraph(paragraph, element_index)
                elements.extend(paragraph_elements)
                element_index += len(paragraph_elements)
        
        # Extract tables with full content
        for i, table in enumerate(doc.tables):
            table_elements = self._process_table(table, element_index)
            elements.extend(table_elements)
            element_index += len(table_elements)
        
        # Extract headers and footers
        header_footer_elements = self._extract_headers_footers(doc, element_index)
        elements.extend(header_footer_elements)
        element_index += len(header_footer_elements)
        
        # Extract any remaining content from document body
        remaining_elements = self._extract_remaining_content(doc, element_index)
        elements.extend(remaining_elements)
        
        return elements

    def _process_paragraph(self, paragraph, start_index: int) -> List[DocumentElement]:
        """Process paragraph and extract all text content."""
        elements = []
        
        # Get full paragraph text
        full_text = paragraph.text.strip()
        if not full_text:
            return elements
        
        # Determine element type
        element_type = self._determine_paragraph_type(paragraph)
        
        # Create coordinates
        coordinates = ElementCoordinates(
            points=[[0, start_index * 20], [800, start_index * 20], 
                   [800, (start_index + 1) * 20], [0, (start_index + 1) * 20]],
            system="DOCX"
        )
        
        # Create metadata
        metadata = ElementMetadata(
            page_number=1,
            coordinates=coordinates,
            language="vi",
            font_size=self._get_paragraph_font_size(paragraph),
            font_weight="bold" if self._is_paragraph_bold(paragraph) else "normal"
        )
        
        # Create element
        element = DocumentElement(
            element_id=generate_element_id(),
            type=element_type,
            content=full_text,
            metadata=metadata
        )
        elements.append(element)
        
        # If paragraph has complex formatting, extract individual runs
        if len(paragraph.runs) > 1:
            for run_idx, run in enumerate(paragraph.runs):
                if run.text.strip():
                    run_element = DocumentElement(
                        element_id=generate_element_id(),
                        type="NarrativeText",
                        content=run.text.strip(),
                        metadata=ElementMetadata(
                            page_number=1,
                            coordinates=coordinates,
                            language="vi",
                            font_size=self._get_run_font_size(run),
                            font_weight="bold" if run.font.bold else "normal"
                        )
                    )
                    elements.append(run_element)
        
        return elements

    def _process_table(self, table, start_index: int) -> List[DocumentElement]:
        """Process table and extract all content."""
        elements = []
        
        if not table.rows:
            return elements
        
        # Extract all text from table
        all_table_text = ""
        table_data = []
        
        for row_idx, row in enumerate(table.rows):
            row_data = []
            for cell_idx, cell in enumerate(row.cells):
                cell_text = cell.text.strip()
                all_table_text += cell_text + " "
                row_data.append(cell_text)
            table_data.append(row_data)
        
        if all_table_text.strip():
            # Create table element with full text
            coordinates = ElementCoordinates(
                points=[[0, start_index * 20], [800, start_index * 20], 
                       [800, (start_index + 1) * 20], [0, (start_index + 1) * 20]],
                system="DOCX"
            )
            
            metadata = ElementMetadata(
                page_number=1,
                coordinates=coordinates,
                language="vi",
                table_title=f"Table with {len(table.rows)} rows"
            )
            
            table_element = DocumentElement(
                element_id=generate_element_id(),
                type="Table",
                content=all_table_text.strip(),
                metadata=metadata
            )
            elements.append(table_element)
            
            # Also create structured table data
            structured_table = self._create_structured_table(table)
            if structured_table.get("rows"):
                structured_element = DocumentElement(
                    element_id=generate_element_id(),
                    type="Table",
                    content=str(structured_table),
                    metadata=metadata
                )
                elements.append(structured_element)
        
        return elements

    def _extract_headers_footers(self, doc: Document, start_index: int) -> List[DocumentElement]:
        """Extract headers and footers content."""
        elements = []
        
        try:
            # Extract headers
            for section in doc.sections:
                if section.header:
                    header_text = ""
                    for paragraph in section.header.paragraphs:
                        header_text += paragraph.text + " "
                    
                    if header_text.strip():
                        coordinates = ElementCoordinates(
                            points=[[0, start_index * 20], [800, start_index * 20], 
                                   [800, (start_index + 1) * 20], [0, (start_index + 1) * 20]],
                            system="DOCX"
                        )
                        
                        metadata = ElementMetadata(
                            page_number=1,
                            coordinates=coordinates,
                            language="vi"
                        )
                        
                        header_element = DocumentElement(
                            element_id=generate_element_id(),
                            type="Title",
                            content=header_text.strip(),
                            metadata=metadata
                        )
                        elements.append(header_element)
                        start_index += 1
                
                # Extract footers
                if section.footer:
                    footer_text = ""
                    for paragraph in section.footer.paragraphs:
                        footer_text += paragraph.text + " "
                    
                    if footer_text.strip():
                        coordinates = ElementCoordinates(
                            points=[[0, start_index * 20], [800, start_index * 20], 
                                   [800, (start_index + 1) * 20], [0, (start_index + 1) * 20]],
                            system="DOCX"
                        )
                        
                        metadata = ElementMetadata(
                            page_number=1,
                            coordinates=coordinates,
                            language="vi"
                        )
                        
                        footer_element = DocumentElement(
                            element_id=generate_element_id(),
                            type="NarrativeText",
                            content=footer_text.strip(),
                            metadata=metadata
                        )
                        elements.append(footer_element)
                        start_index += 1
                        
        except Exception as e:
            logger.warning(f"Error extracting headers/footers: {e}")
        
        return elements

    def _extract_remaining_content(self, doc: Document, start_index: int) -> List[DocumentElement]:
        """Extract any remaining content from document."""
        elements = []
        
        try:
            # Extract content from document body
            body_text = ""
            for element in doc.element.body:
                if element.tag.endswith('p'):  # Paragraph
                    for child in element:
                        if child.tag.endswith('r'):  # Run
                            for grandchild in child:
                                if grandchild.tag.endswith('t'):  # Text
                                    body_text += grandchild.text + " "
                elif element.tag.endswith('tbl'):  # Table
                    body_text += "[TABLE] "
            
            if body_text.strip():
                coordinates = ElementCoordinates(
                    points=[[0, start_index * 20], [800, start_index * 20], 
                           [800, (start_index + 1) * 20], [0, (start_index + 1) * 20]],
                    system="DOCX"
                )
                
                metadata = ElementMetadata(
                    page_number=1,
                    coordinates=coordinates,
                    language="vi"
                )
                
                remaining_element = DocumentElement(
                    element_id=generate_element_id(),
                    type="NarrativeText",
                    content=body_text.strip(),
                    metadata=metadata
                )
                elements.append(remaining_element)
                
        except Exception as e:
            logger.warning(f"Error extracting remaining content: {e}")
        
        return elements

    def _determine_paragraph_type(self, paragraph) -> str:
        """Determine the type of paragraph based on its characteristics."""
        text = paragraph.text.strip()
        style = paragraph.style.name if paragraph.style else "Normal"
        
        # Check if it's likely a title
        if style.lower() in ['title', 'heading 1', 'heading 2', 'heading 3']:
            return "Title"
        
        # Check if it's a list item
        if text.startswith(('•', '-', '*', '1.', '2.', '3.', 'a.', 'b.', 'c.')):
            return "ListItem"
        
        # Check if it's a header/footer
        if len(text) < 100 and (text.isupper() or text.isdigit()):
            return "Title"
        
        # Default to narrative text
        return "NarrativeText"

    def _get_paragraph_font_size(self, paragraph) -> Optional[float]:
        """Get the font size of the paragraph."""
        try:
            if paragraph.runs:
                # Get font size from the first run
                run = paragraph.runs[0]
                if hasattr(run, 'font') and run.font.size:
                    return run.font.size.pt
        except:
            pass
        return None

    def _get_run_font_size(self, run) -> Optional[float]:
        """Get the font size of a run."""
        try:
            if hasattr(run, 'font') and run.font.size:
                return run.font.size.pt
        except:
            pass
        return None

    def _is_paragraph_bold(self, paragraph) -> bool:
        """Check if the paragraph is bold."""
        try:
            if paragraph.runs:
                # Check if any run is bold
                for run in paragraph.runs:
                    if hasattr(run, 'font') and run.font.bold:
                        return True
        except:
            pass
        return False

    def _create_structured_table(self, table) -> Dict[str, Any]:
        """Create structured table data."""
        if not table.rows:
            return {"headers": [], "rows": []}
        
        # Extract headers from first row
        headers = []
        for cell in table.rows[0].cells:
            headers.append(cell.text.strip())
        
        # Extract rows
        rows = []
        for row_idx, row in enumerate(table.rows[1:], 1):
            row_data = {}
            for col_idx, cell in enumerate(row.cells):
                if col_idx < len(headers):
                    header = headers[col_idx] if headers[col_idx] else f"col_{col_idx}"
                    row_data[header] = cell.text.strip()
                else:
                    row_data[f"col_{col_idx}"] = cell.text.strip()
            rows.append(row_data)
        
        return {
            "headers": headers,
            "rows": rows
        } 