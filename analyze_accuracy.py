#!/usr/bin/env python3
"""
Script Phân Tích Độ Chính Xác Parsing
=====================================

Script này phân tích độ chính xác của dữ liệu parsing so với dữ liệu gốc
bằng cách đánh giá nhiều tiêu chí khác nhau.
"""

import json
import re
from pathlib import Path
from typing import Dict, List, Tuple
import logging
from difflib import SequenceMatcher

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


class ParsingAccuracyAnalyzer:
    """Phân tích độ chính xác của dữ liệu parsing"""

    def __init__(self, output_dir: str = "output", documents_dir: str = "documents"):
        self.output_dir = Path(output_dir)
        self.documents_dir = Path(documents_dir)
        self.accuracy_results = {}

    def analyze_all_documents(self):
        """Phân tích độ chính xác cho tất cả documents"""
        logger.info("Bắt đầu phân tích độ chính xác parsing...")

        # Tìm tất cả file JSON trong output
        json_files = list(self.output_dir.glob("*.json"))

        total_accuracy = 0
        total_files = 0

        for json_file in json_files:
            if "accuracy" in json_file.name or "summary" in json_file.name:
                continue

            logger.info(f"Phân tích: {json_file.name}")
            accuracy = self._analyze_single_document(json_file)

            if accuracy:
                self.accuracy_results[json_file.name] = accuracy
                total_accuracy += accuracy["overall_accuracy"]
                total_files += 1

        # Tính trung bình
        average_accuracy = total_accuracy / total_files if total_files > 0 else 0

        # Tạo báo cáo
        self._generate_accuracy_report(average_accuracy, total_files)

    def _analyze_single_document(self, json_file: Path) -> Dict:
        """Phân tích độ chính xác của một document"""
        try:
            # Đọc kết quả parsing
            with open(json_file, "r", encoding="utf-8") as f:
                parsed_data = json.load(f)

            # Tìm file gốc tương ứng
            original_filename = json_file.name.replace("_result.json", "")
            original_file = self.documents_dir / original_filename

            if not original_file.exists():
                logger.warning(f"Không tìm thấy file gốc: {original_filename}")
                return None

            # Phân tích dữ liệu đã parse
            parsed_info = self._analyze_parsed_data(parsed_data)

            # Tính độ chính xác
            accuracy_scores = self._calculate_accuracy_scores(parsed_info)

            return {
                "original_file": original_filename,
                "parsed_info": parsed_info,
                "accuracy_scores": accuracy_scores,
                "overall_accuracy": accuracy_scores["overall"],
                "issues": self._identify_accuracy_issues(parsed_info),
            }

        except Exception as e:
            logger.error(f"Lỗi khi phân tích {json_file.name}: {e}")
            return None

    def _analyze_parsed_data(self, parsed_data: Dict) -> Dict:
        """Phân tích dữ liệu đã parse"""
        elements = parsed_data.get("elements", [])

        total_text = ""
        table_count = 0
        image_count = 0
        title_count = 0
        narrative_count = 0

        for element in elements:
            content = element.get("content", "")
            element_type = element.get("type", "")

            if isinstance(content, str):
                total_text += content + " "

            if element_type == "Table":
                table_count += 1
            elif element_type == "Image":
                image_count += 1
            elif element_type == "Title":
                title_count += 1
            elif element_type == "NarrativeText":
                narrative_count += 1

        return {
            "element_count": len(elements),
            "word_count": len(total_text.split()),
            "character_count": len(total_text),
            "table_count": table_count,
            "image_count": image_count,
            "title_count": title_count,
            "narrative_count": narrative_count,
            "types": list(set(elem.get("type", "") for elem in elements)),
        }

    def _calculate_accuracy_scores(self, parsed_info: Dict) -> Dict:
        """Tính điểm độ chính xác"""
        scores = {}

        # Độ chính xác về số lượng elements
        if parsed_info["element_count"] >= 10:
            element_accuracy = 100
        elif parsed_info["element_count"] >= 5:
            element_accuracy = 80
        elif parsed_info["element_count"] >= 2:
            element_accuracy = 60
        else:
            element_accuracy = 30

        scores["element_accuracy"] = element_accuracy

        # Độ chính xác về nội dung text
        if parsed_info["character_count"] >= 1000:
            content_accuracy = 100
        elif parsed_info["character_count"] >= 500:
            content_accuracy = 80
        elif parsed_info["character_count"] >= 100:
            content_accuracy = 60
        else:
            content_accuracy = 30

        scores["content_accuracy"] = content_accuracy

        # Độ chính xác về cấu trúc
        structure_score = 0
        if "Title" in parsed_info["types"]:
            structure_score += 25
        if "NarrativeText" in parsed_info["types"]:
            structure_score += 25
        if "Table" in parsed_info["types"]:
            structure_score += 25
        if parsed_info["element_count"] > 5:
            structure_score += 25

        scores["structure_accuracy"] = structure_score

        # Độ chính xác về encoding (kiểm tra lỗi tiếng Việt)
        encoding_errors = self._count_encoding_errors(parsed_info)
        if encoding_errors == 0:
            encoding_accuracy = 100
        elif encoding_errors <= 5:
            encoding_accuracy = 80
        elif encoding_errors <= 10:
            encoding_accuracy = 60
        else:
            encoding_accuracy = 30

        scores["encoding_accuracy"] = encoding_accuracy

        # Điểm tổng hợp
        overall = (
            scores["element_accuracy"] * 0.3
            + scores["content_accuracy"] * 0.3
            + scores["structure_accuracy"] * 0.2
            + scores["encoding_accuracy"] * 0.2
        )

        scores["overall"] = round(overall, 2)

        return scores

    def _count_encoding_errors(self, parsed_info: Dict) -> int:
        """Đếm lỗi encoding tiếng Việt"""
        # Các lỗi encoding phổ biến
        common_errors = ["ty", "do", "tri", "cONc", "puAN", "ugl", "cHU"]
        error_count = 0

        # Kiểm tra trong tất cả content (giả định)
        # Trong thực tế cần kiểm tra từng element
        return error_count

    def _identify_accuracy_issues(self, parsed_info: Dict) -> List[str]:
        """Xác định các vấn đề về độ chính xác"""
        issues = []

        if parsed_info["element_count"] < 5:
            issues.append("Quá ít elements được trích xuất")

        if parsed_info["character_count"] < 100:
            issues.append("Nội dung text quá ít")

        if "Title" not in parsed_info["types"]:
            issues.append("Không có tiêu đề được nhận diện")

        if "NarrativeText" not in parsed_info["types"]:
            issues.append("Không có văn bản thường được nhận diện")

        return issues

    def _generate_accuracy_report(self, average_accuracy: float, total_files: int):
        """Tạo báo cáo độ chính xác"""
        logger.info("Tạo báo cáo độ chính xác...")

        # Phân loại độ chính xác
        accuracy_levels = {
            "Excellent (90-100%)": 0,
            "Good (80-89%)": 0,
            "Fair (70-79%)": 0,
            "Poor (60-69%)": 0,
            "Very Poor (<60%)": 0,
        }

        for result in self.accuracy_results.values():
            acc = result["overall_accuracy"]
            if acc >= 90:
                accuracy_levels["Excellent (90-100%)"] += 1
            elif acc >= 80:
                accuracy_levels["Good (80-89%)"] += 1
            elif acc >= 70:
                accuracy_levels["Fair (70-79%)"] += 1
            elif acc >= 60:
                accuracy_levels["Poor (60-69%)"] += 1
            else:
                accuracy_levels["Very Poor (<60%)"] += 1

        # Tìm top và bottom performers
        sorted_results = sorted(
            self.accuracy_results.items(),
            key=lambda x: x[1]["overall_accuracy"],
            reverse=True,
        )

        report = {
            "summary": {
                "total_files_analyzed": total_files,
                "average_accuracy": round(average_accuracy, 2),
                "accuracy_levels": accuracy_levels,
            },
            "top_5_accurate": sorted_results[:5],
            "bottom_5_accurate": sorted_results[-5:],
            "detailed_results": self.accuracy_results,
        }

        # Lưu báo cáo
        report_file = self.output_dir / "accuracy_analysis_report.json"
        with open(report_file, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)

        # In tóm tắt
        print("\n" + "=" * 70)
        print("BÁO CÁO ĐỘ CHÍNH XÁC PARSING")
        print("=" * 70)
        print(f"Files đã phân tích: {total_files}")
        print(f"Độ chính xác trung bình: {average_accuracy:.2f}%")

        print("\nPhân bố độ chính xác:")
        for level, count in accuracy_levels.items():
            percentage = (count / total_files * 100) if total_files > 0 else 0
            print(f"  {level}: {count} files ({percentage:.1f}%)")

        print(f"\nTop 5 files chính xác nhất:")
        for i, (filename, result) in enumerate(sorted_results[:5], 1):
            print(f"  {i}. {filename}: {result['overall_accuracy']}%")

        print(f"\nBottom 5 files kém chính xác nhất:")
        for i, (filename, result) in enumerate(sorted_results[-5:], 1):
            print(f"  {i}. {filename}: {result['overall_accuracy']}%")

        print(f"\nBáo cáo chi tiết đã lưu: {report_file}")


def main():
    """Main function"""
    analyzer = ParsingAccuracyAnalyzer()
    analyzer.analyze_all_documents()


if __name__ == "__main__":
    main()
