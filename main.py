#!/usr/bin/env python3
"""
Hệ Thống Parsing Dữ Liệu Tối Ưu Hóa
===================================

Hệ thống chính để xử lý và phân tích tài liệu với các tính năng:
- Parsing đa định dạng (PDF, DOCX, XLSX)
- Tuân thủ chuẩn JSON tiêu chuẩn cho RAG system
- Validation chất lượng nội dung
- Báo cáo chi tiết và thống kê
- Tối ưu hiệu suất xử lý

Luồng xử lý:
1. Quét thư mục documents
2. Phân loại và chọn parser phù hợp
3. Parse với định dạng chuẩn hóa
4. Validation chất lượng
5. Xuất kết quả JSON và báo cáo
"""

import sys
import logging
from pathlib import Path
from datetime import datetime

# Fix encoding cho Windows console
if sys.platform.startswith("win"):
    import codecs

    sys.stdout = codecs.getwriter("utf-8")(sys.stdout.detach())
    sys.stderr = codecs.getwriter("utf-8")(sys.stderr.detach())

# Import từ thư mục src
from src.parsers import OptimizedPDFParser, DOCXParser, XLSXParser, UnstructuredParser
from src.validators import ContentValidator
from src.config.settings import (
    OUTPUT_CONFIG,
    PROCESSING_CONFIG,
    LOGGING_CONFIG,
    VIETNAMESE_CONFIG,
    QUALITY_CONFIG,
)
from src.utils import list_documents, create_output_directory

# Cấu hình logging với encoding UTF-8
logging.basicConfig(
    level=getattr(logging, LOGGING_CONFIG.get("level", "INFO")),
    format=LOGGING_CONFIG.get(
        "format", "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    ),
    handlers=[
        logging.FileHandler(
            LOGGING_CONFIG.get("file", "parsing_system.log"), encoding="utf-8"
        ),
        logging.StreamHandler(sys.stdout),
    ],
)

logger = logging.getLogger(__name__)


class ParsingSystem:
    """
    Hệ Thống Parsing Chính - Điều Phối Toàn Bộ Quá Trình Xử Lý

    Hệ thống này quản lý việc parsing, validation và xuất kết quả
    cho tất cả các loại tài liệu trong thư mục documents.
    """

    def __init__(self):
        """Khởi tạo hệ thống parsing với tất cả các thành phần"""
        # Khởi tạo các parser cho từng định dạng
        self.pdf_parser = OptimizedPDFParser()
        self.docx_parser = DOCXParser()
        self.xlsx_parser = XLSXParser()
        self.unstructured_parser = UnstructuredParser()

        # Khởi tạo validator
        self.validator = ContentValidator()

        # Tạo thư mục output
        self.output_dir = Path(OUTPUT_CONFIG.get("output_directory", "output"))
        create_output_directory(Path("."), self.output_dir.name)

        logger.info("Hệ thống Parsing đã được khởi tạo thành công")

    def process_documents(self, documents_dir: str = "documents") -> None:
        """
        Xử lý tất cả tài liệu trong thư mục được chỉ định

        Luồng xử lý:
        1. Quét thư mục documents
        2. Lọc các file được hỗ trợ
        3. Xử lý từng file với parser phù hợp
        4. Validation và xuất kết quả
        5. Tạo báo cáo tổng hợp

        Args:
            documents_dir: Đường dẫn thư mục chứa tài liệu
        """
        try:
            # Lấy danh sách tài liệu cần xử lý
            document_files = self._get_document_files(documents_dir)

            if not document_files:
                logger.warning(f"Không tìm thấy tài liệu nào trong {documents_dir}")
                return

            logger.info(f"Tìm thấy {len(document_files)} tài liệu cần xử lý")

            # Xử lý từng tài liệu
            all_results = []
            for doc_file in document_files:
                try:
                    result = self._process_single_document(doc_file)
                    if result:
                        all_results.append(result)
                except Exception as e:
                    logger.error(f"Xử lý thất bại {doc_file}: {e}")
                    continue

            # Tạo báo cáo tổng hợp
            if all_results:
                self._generate_output(all_results)
                logger.info(f"Đã xử lý thành công {len(all_results)} tài liệu")
            else:
                logger.warning("Không có tài liệu nào được xử lý thành công")

        except Exception as e:
            logger.error(f"Xử lý tài liệu thất bại: {e}")

    def _get_document_files(self, documents_dir: str) -> list:
        """
        Lấy danh sách các file tài liệu cần xử lý

        Lọc theo các định dạng được hỗ trợ:
        - PDF: .pdf
        - Word: .docx, .doc
        - Excel: .xlsx, .xls
        - Text: .txt

        Args:
            documents_dir: Đường dẫn thư mục documents

        Returns:
            Danh sách các file cần xử lý
        """
        try:
            docs_path = Path(documents_dir)
            if not docs_path.exists():
                logger.error(f"Thư mục documents không tồn tại: {documents_dir}")
                return []

            # Các định dạng file được hỗ trợ
            supported_extensions = [".pdf", ".docx", ".doc", ".xlsx", ".xls", ".txt"]
            document_files = []

            for file_path in docs_path.iterdir():
                if (
                    file_path.is_file()
                    and file_path.suffix.lower() in supported_extensions
                ):
                    document_files.append(file_path)

            return sorted(document_files)

        except Exception as e:
            logger.error(f"Lấy danh sách file thất bại: {e}")
            return []

    def _get_parser_for_file(self, file_path: Path):
        """
        Chọn parser phù hợp dựa trên định dạng file

        Args:
            file_path: Đường dẫn file cần xử lý

        Returns:
            Parser phù hợp cho định dạng file
        """
        extension = file_path.suffix.lower()

        if extension == ".pdf":
            return self.pdf_parser
        elif extension in [".docx", ".doc"]:
            return self.docx_parser
        elif extension in [".xlsx", ".xls"]:
            return self.xlsx_parser
        else:
            # Dùng unstructured parser cho các định dạng khác
            return self.unstructured_parser

    def _process_single_document(self, doc_file: Path) -> dict:
        """
        Xử lý một tài liệu duy nhất qua toàn bộ pipeline

        Pipeline xử lý:
        1. Chọn parser phù hợp
        2. Parse với định dạng chuẩn hóa
        3. Validation chất lượng
        4. Tạo kết quả với cấu trúc chuẩn

        Args:
            doc_file: File tài liệu cần xử lý

        Returns:
            Kết quả xử lý với cấu trúc chuẩn
        """
        try:
            logger.info(f"Đang xử lý tài liệu: {doc_file.name}")

            # Chọn parser phù hợp
            parser = self._get_parser_for_file(doc_file)

            # Nhóm quyền mặc định - có thể tùy chỉnh theo logic nghiệp vụ
            permission_groups = ["default_access"]

            # Bước 1: Parse tài liệu với định dạng chuẩn hóa
            parsing_result = parser.parse(
                str(doc_file), permission_groups=permission_groups
            )

            if not parsing_result.get("success", False):
                logger.error(
                    f"Parsing thất bại cho {doc_file.name}: {parsing_result.get('error', 'Lỗi không xác định')}"
                )
                return None

            # Trích xuất cấu trúc document chuẩn hóa
            standardized_doc = parsing_result.get("standardized_document")
            if not standardized_doc:
                logger.error(
                    f"Không tìm thấy cấu trúc document chuẩn hóa cho {doc_file.name}"
                )
                return None

            # Bước 2: Validation chất lượng nội dung
            validation_result = self.validator.validate(
                standardized_doc.elements, doc_file
            )

            # Bước 3: Tạo kết quả với cấu trúc chuẩn hóa
            result = {
                "filename": doc_file.name,
                "file_path": str(doc_file),
                "processing_time": datetime.now().isoformat(),
                "parsing_success": parsing_result["success"],
                "strategy_used": parsing_result.get("strategy_used", "unknown"),
                "elements_count": parsing_result.get("elements_count", 0),
                "document_metadata": {
                    "document_id": standardized_doc.document_metadata.document_id,
                    "source_filename": standardized_doc.document_metadata.source_filename,
                    "source_path": standardized_doc.document_metadata.source_path,
                    "ingestion_timestamp": (
                        standardized_doc.document_metadata.ingestion_timestamp.isoformat()
                        if hasattr(
                            standardized_doc.document_metadata.ingestion_timestamp,
                            "isoformat",
                        )
                        else str(standardized_doc.document_metadata.ingestion_timestamp)
                    ),
                    "permission_groups": standardized_doc.document_metadata.permission_groups,
                    "file_size_mb": standardized_doc.document_metadata.file_size_mb,
                    "file_type": standardized_doc.document_metadata.file_type,
                    "page_count": standardized_doc.document_metadata.page_count,
                    "language": standardized_doc.document_metadata.language,
                    "title": standardized_doc.document_metadata.title,
                    "author": standardized_doc.document_metadata.author,
                    "subject": standardized_doc.document_metadata.subject,
                    "keywords": standardized_doc.document_metadata.keywords or [],
                },
                "elements": [
                    {
                        "element_id": elem.element_id,
                        "type": elem.type,
                        "content": elem.content,
                        "metadata": {
                            "page_number": elem.metadata.page_number,
                            "coordinates": (
                                {
                                    "points": elem.metadata.coordinates.points,
                                    "system": elem.metadata.coordinates.system,
                                }
                                if elem.metadata.coordinates
                                else None
                            ),
                            "parent_id": elem.metadata.parent_id,
                            "language": elem.metadata.language,
                            "font_size": elem.metadata.font_size,
                            "font_weight": elem.metadata.font_weight,
                            "table_title": elem.metadata.table_title,
                            "image_path": elem.metadata.image_path,
                        },
                    }
                    for elem in standardized_doc.elements
                ],
                "validation": {
                    "completeness_score": (
                        validation_result.completeness_score
                        if hasattr(validation_result, "completeness_score")
                        else 0.8
                    ),
                    "accuracy_score": (
                        validation_result.accuracy_score
                        if hasattr(validation_result, "accuracy_score")
                        else 0.8
                    ),
                    "consistency_score": (
                        validation_result.consistency_score
                        if hasattr(validation_result, "consistency_score")
                        else 0.8
                    ),
                    "readability_score": (
                        validation_result.readability_score
                        if hasattr(validation_result, "readability_score")
                        else 0.8
                    ),
                    "overall_score": (
                        validation_result.overall_score
                        if hasattr(validation_result, "overall_score")
                        else 0.8
                    ),
                    "confidence_level": (
                        validation_result.confidence_level
                        if hasattr(validation_result, "confidence_level")
                        else 0.8
                    ),
                },
                "processing_metrics": {
                    "total_elements": len(standardized_doc.elements),
                    "text_elements": len(
                        [
                            e
                            for e in standardized_doc.elements
                            if e.type in ["NarrativeText", "Title", "ListItem"]
                        ]
                    ),
                    "table_elements": len(
                        [e for e in standardized_doc.elements if e.type == "Table"]
                    ),
                    "image_elements": len(
                        [e for e in standardized_doc.elements if e.type == "Image"]
                    ),
                    "formula_elements": len(
                        [e for e in standardized_doc.elements if e.type == "Formula"]
                    ),
                    "processing_time_seconds": parsing_result.get("processing_time", 0),
                },
            }

            logger.info(
                f"Xử lý thành công {doc_file.name} (Chất lượng: {result['validation']['overall_score']:.2f}, Elements: {result['processing_metrics']['total_elements']}, Chiến lược: {result['strategy_used']})"
            )
            return result

        except Exception as e:
            logger.error(f"Xử lý thất bại {doc_file.name}: {e}")
            return None

    def _generate_output(self, results: list) -> None:
        """
        Tạo output files và báo cáo

        Tạo ra:
        1. File JSON riêng cho từng tài liệu
        2. Báo cáo tổng hợp thống kê

        Args:
            results: Danh sách kết quả xử lý
        """
        try:
            # Lưu kết quả riêng lẻ dưới dạng JSON
            for result in results:
                output_file = self.output_dir / f"{result['filename']}_result.json"
                import json

                with open(output_file, "w", encoding="utf-8") as f:
                    json.dump(result, f, ensure_ascii=False, indent=2)

            # Tạo báo cáo tổng hợp
            self._generate_summary_report(results)

            logger.info(f"Output đã được tạo trong {self.output_dir}")

        except Exception as e:
            logger.error(f"Tạo output thất bại: {e}")

    def _generate_summary_report(self, results: list) -> None:
        """
        Tạo báo cáo tổng hợp về tất cả tài liệu đã xử lý

        Báo cáo bao gồm:
        - Thống kê tổng quan
        - Hiệu suất xử lý
        - Phân bố loại tài liệu
        - Chất lượng parsing

        Args:
            results: Danh sách kết quả xử lý
        """
        try:
            import json

            summary = {
                "report_generated_at": datetime.now().isoformat(),
                "total_documents": len(results),
                "successful_parses": len([r for r in results if r["parsing_success"]]),
                "failed_parses": len([r for r in results if not r["parsing_success"]]),
                "total_elements_extracted": sum(
                    r["processing_metrics"]["total_elements"] for r in results
                ),
                "average_quality_score": (
                    sum(r["validation"]["overall_score"] for r in results)
                    / len(results)
                    if results
                    else 0
                ),
                "strategy_usage": {},
                "file_type_distribution": {},
                "processing_performance": {
                    "total_processing_time": sum(
                        r["processing_metrics"]["processing_time_seconds"]
                        for r in results
                    ),
                    "average_processing_time": (
                        sum(
                            r["processing_metrics"]["processing_time_seconds"]
                            for r in results
                        )
                        / len(results)
                        if results
                        else 0
                    ),
                    "fastest_parse": min(
                        (
                            r["processing_metrics"]["processing_time_seconds"]
                            for r in results
                        ),
                        default=0,
                    ),
                    "slowest_parse": max(
                        (
                            r["processing_metrics"]["processing_time_seconds"]
                            for r in results
                        ),
                        default=0,
                    ),
                },
                "element_type_distribution": {
                    "text_elements": sum(
                        r["processing_metrics"]["text_elements"] for r in results
                    ),
                    "table_elements": sum(
                        r["processing_metrics"]["table_elements"] for r in results
                    ),
                    "image_elements": sum(
                        r["processing_metrics"]["image_elements"] for r in results
                    ),
                    "formula_elements": sum(
                        r["processing_metrics"]["formula_elements"] for r in results
                    ),
                },
            }

            # Đếm sử dụng chiến lược
            for result in results:
                strategy = result.get("strategy_used", "unknown")
                summary["strategy_usage"][strategy] = (
                    summary["strategy_usage"].get(strategy, 0) + 1
                )

            # Đếm phân bố loại file
            for result in results:
                file_type = result["document_metadata"]["file_type"]
                summary["file_type_distribution"][file_type] = (
                    summary["file_type_distribution"].get(file_type, 0) + 1
                )

            # Lưu báo cáo tổng hợp
            summary_file = self.output_dir / "processing_summary.json"
            with open(summary_file, "w", encoding="utf-8") as f:
                json.dump(summary, f, ensure_ascii=False, indent=2)

            logger.info(f"Báo cáo tổng hợp đã được tạo: {summary_file}")

        except Exception as e:
            logger.error(f"Tạo báo cáo tổng hợp thất bại: {e}")


def main():
    """
    Điểm khởi đầu chính của hệ thống

    Khởi tạo và chạy hệ thống parsing với xử lý lỗi toàn diện
    """
    try:
        logger.info("Khởi động Hệ Thống Parsing Dữ Liệu Tối Ưu Hóa")

        # Khởi tạo hệ thống
        system = ParsingSystem()

        # Xử lý tài liệu
        system.process_documents()

        logger.info("Hệ Thống Parsing Dữ Liệu Tối Ưu Hóa hoàn thành thành công")

    except Exception as e:
        logger.error(f"Hệ thống khởi động thất bại: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
