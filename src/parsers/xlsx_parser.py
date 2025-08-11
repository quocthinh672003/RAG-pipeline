"""
XLSX Parser using openpyxl for Excel file extraction.
Provides sheet data, formulas, and metadata extraction from .xlsx files.
Outputs standardized JSON format following the proposed structure.
"""

import logging
from pathlib import Path
from typing import Dict, Any, List, Optional
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter
from .base_parser import BaseParser
from ..core.json_schema import (
    ElementMetadata, DocumentElement, create_standardized_document,
    ElementCoordinates, generate_element_id
)
from ..config.settings import PARSING_CONFIG

logger = logging.getLogger(__name__)


class XLSXParser(BaseParser):
    """XLSX parser for Excel files."""

    def __init__(self):
        super().__init__(supported_extensions=['.xlsx', '.xls'], parser_name="XLSXParser")
        self.max_file_size_mb = PARSING_CONFIG.get("max_file_size_mb", 100)
        self.extract_metadata = PARSING_CONFIG.get("extract_metadata", True)
        self.extract_formulas = PARSING_CONFIG.get("extract_formulas", True)
        logger.info("XLSX Parser initialized")

    def parse(self, file_path: Path, permission_groups: List[str] = None) -> Dict[str, Any]:
        """Parse XLSX document and return standardized JSON format."""
        # Convert string to Path if needed
        if isinstance(file_path, str):
            file_path = Path(file_path)

        if not self.validate_file(file_path):
            raise ValueError(f"Invalid XLSX file: {file_path}")

        try:
            logger.info(f"Parsing XLSX: {file_path.name}")
            
            # Load workbook
            workbook = load_workbook(file_path, data_only=False)
            
            # Extract elements with enhanced metadata
            elements = self._extract_elements(workbook)
            
            # Create standardized document
            standardized_doc = create_standardized_document(
                filename=file_path.name,
                file_path=str(file_path),
                elements=elements,
                permission_groups=permission_groups,
                language="vi"
            )
            
            # Convert to dict for compatibility
            result = standardized_doc.to_dict()
            result["success"] = True
            
            logger.info(f"Successfully parsed: {file_path.name}")
            return result

        except Exception as e:
            logger.error(f"XLSX parsing failed for {file_path}: {e}")
            raise

    def _extract_elements(self, workbook) -> List[DocumentElement]:
        """Extract document elements with enhanced metadata."""
        elements = []
        
        # Process each sheet
        for sheet_name in workbook.sheetnames:
            sheet = workbook[sheet_name]
            
            # Create sheet title element
            title_coordinates = ElementCoordinates(
                points=[[0, 0], [800, 0], [800, 30], [0, 30]],
                system="XLSX"
            )
            
            title_metadata = ElementMetadata(
                page_number=1,
                coordinates=title_coordinates,
                language="vi",
                font_size=16,
                font_weight="bold"
            )
            
            title_element = DocumentElement(
                element_id=generate_element_id(),
                type="Title",
                content=f"Sheet: {sheet_name}",
                metadata=title_metadata
            )
            elements.append(title_element)
            
            # Extract table data from sheet
            tables = self._extract_sheet_tables(sheet, sheet_name)
            for table in tables:
                table_coordinates = ElementCoordinates(
                    points=[[0, len(elements) * 30], [800, len(elements) * 30], 
                           [800, (len(elements) + 1) * 30], [0, (len(elements) + 1) * 30]],
                    system="XLSX"
                )
                
                table_metadata = ElementMetadata(
                    page_number=1,
                    coordinates=table_coordinates,
                    language="vi",
                    table_title=f"Table in {sheet_name}"
                )
                
                table_element = DocumentElement(
                    element_id=generate_element_id(),
                    type="Table",
                    content=table,
                    metadata=table_metadata
                )
                elements.append(table_element)
            
            # Extract non-table data as narrative text
            non_table_data = self._extract_non_table_data(sheet)
            if non_table_data:
                text_coordinates = ElementCoordinates(
                    points=[[0, len(elements) * 30], [800, len(elements) * 30], 
                           [800, (len(elements) + 1) * 30], [0, (len(elements) + 1) * 30]],
                    system="XLSX"
                )
                
                text_metadata = ElementMetadata(
                    page_number=1,
                    coordinates=text_coordinates,
                    language="vi"
                )
                
                text_element = DocumentElement(
                    element_id=generate_element_id(),
                    type="NarrativeText",
                    content=non_table_data,
                    metadata=text_metadata
                )
                elements.append(text_element)
        
        return elements

    def _extract_sheet_tables(self, sheet, sheet_name: str) -> List[Dict[str, Any]]:
        """Extract table data from a sheet."""
        tables = []
        
        # Extract named tables
        for table in sheet.tables:
            table_data = {
                "name": table.name,
                "ref": table.ref,
                "headers": [],
                "rows": []
            }
            
            # Get table data
            for row_idx, row in enumerate(sheet[table.ref]):
                row_data = {}
                for col_idx, cell in enumerate(row):
                    cell_value = self._get_cell_value(cell)
                    if row_idx == 0:  # Header row
                        table_data["headers"].append(str(cell_value) if cell_value else f"col_{col_idx}")
                    else:  # Data row
                        if col_idx < len(table_data["headers"]):
                            header = table_data["headers"][col_idx]
                            row_data[header] = cell_value
                        else:
                            row_data[f"col_{col_idx}"] = cell_value
                
                if row_idx > 0:  # Skip header row
                    table_data["rows"].append(row_data)
            
            tables.append(table_data)
        
        # If no named tables, create a table from the sheet data
        if not tables and sheet.max_row > 1 and sheet.max_column > 1:
            table_data = {
                "name": f"Sheet_{sheet_name}_Data",
                "ref": f"A1:{get_column_letter(sheet.max_column)}{sheet.max_row}",
                "headers": [],
                "rows": []
            }
            
            # Extract headers from first row
            for col in range(1, sheet.max_column + 1):
                cell = sheet.cell(row=1, column=col)
                header_value = self._get_cell_value(cell)
                table_data["headers"].append(str(header_value) if header_value else f"col_{col}")
            
            # Extract data rows
            for row in range(2, sheet.max_row + 1):
                row_data = {}
                for col in range(1, sheet.max_column + 1):
                    cell = sheet.cell(row=row, column=col)
                    cell_value = self._get_cell_value(cell)
                    if col <= len(table_data["headers"]):
                        header = table_data["headers"][col - 1]
                        row_data[header] = cell_value
                    else:
                        row_data[f"col_{col}"] = cell_value
                
                if any(cell_value for cell_value in row_data.values()):
                    table_data["rows"].append(row_data)
            
            if table_data["rows"]:
                tables.append(table_data)
        
        return tables

    def _extract_non_table_data(self, sheet) -> str:
        """Extract non-table data from sheet as text."""
        text_parts = []
        
        # Extract cell data that's not part of tables
        for row in range(1, sheet.max_row + 1):
            row_text = []
            for col in range(1, sheet.max_column + 1):
                cell = sheet.cell(row=row, column=col)
                cell_value = self._get_cell_value(cell)
                if cell_value:
                    row_text.append(str(cell_value))
            
            if row_text:
                text_parts.append(" | ".join(row_text))
        
        return "\n".join(text_parts)

    def _get_cell_value(self, cell) -> Any:
        """Get cell value, handling different types."""
        if cell.value is None:
            return None
        
        # Handle formulas
        if cell.data_type == 'f' and self.extract_formulas:
            return f"={cell.value}"
        
        # Handle dates
        if cell.data_type == 'd':
            return cell.value.isoformat() if hasattr(cell.value, 'isoformat') else str(cell.value)
        
        # Handle numbers
        if cell.data_type == 'n':
            return cell.value
        
        # Handle text
        return str(cell.value).strip() 