import logging
from pathlib import Path
from typing import Dict, Any, List, Optional
from .base_validator import BaseValidator
from ..core.interfaces import QualityMetrics

logger = logging.getLogger(__name__)


class ContentValidator(BaseValidator):
    """Content validator for ensuring document quality."""

    def __init__(self):
        """Initialize the content validator."""
        super().__init__()
        self.required_fields = ["elements", "document_metadata"]
        self.min_text_length = 10
        self.min_elements = 1
        logger.info("Content Validator initialized")

    def validate(self, content: Dict[str, Any], file_path: Path) -> QualityMetrics:
        """Validate content quality and return metrics."""
        try:
            logger.info(f"Validating content from: {file_path.name}")

            # Calculate individual quality scores
            completeness_score = self._calculate_completeness_score(content)
            accuracy_score = self._calculate_accuracy_score(content)
            consistency_score = self._calculate_consistency_score(content)
            readability_score = self._calculate_readability_score(content)

            # Calculate overall score
            overall_score = self._calculate_overall_score(
                [
                    completeness_score,
                    accuracy_score,
                    accuracy_score,
                    readability_score,
                ]
            )

            # Calculate confidence level
            confidence_level = self._calculate_confidence_level(content)

            metrics = QualityMetrics(
                completeness_score=completeness_score,
                accuracy_score=accuracy_score,
                consistency_score=consistency_score,
                readability_score=readability_score,
                overall_score=overall_score,
                confidence_level=confidence_level,
            )

            logger.info(f"Validation completed. Overall score: {overall_score:.3f}")
            return metrics

        except Exception as e:
            logger.error(f"Content validation failed: {e}")
            # Return default low-quality metrics
            return QualityMetrics(
                completeness_score=0.0,
                accuracy_score=0.0,
                consistency_score=0.0,
                readability_score=0.0,
                overall_score=0.0,
                confidence_level=0.0,
            )

    def get_validation_criteria(self) -> List[str]:
        """Get list of validation criteria."""
        return [
            "completeness_check",
            "accuracy_check",
            "consistency_check",
            "readability_check",
            "required_fields_check",
            "elements_check",
            "metadata_check",
        ]

    def _calculate_completeness_score(self, content: Dict[str, Any]) -> float:
        """Calculate completeness score based on required fields and elements."""
        try:
            score = 0.0
            total_fields = len(self.required_fields)

            # Check required fields
            for field in self.required_fields:
                if field in content and content[field]:
                    score += 1.0

            # Check elements structure
            if "elements" in content and isinstance(content["elements"], list):
                elements = content["elements"]
                if len(elements) >= self.min_elements:
                    score += 0.5
                    
                    # Check element completeness
                    valid_elements = 0
                    for element in elements:
                        if self._is_element_valid(element):
                            valid_elements += 1
                    
                    if valid_elements > 0:
                        score += 0.25 * (valid_elements / len(elements))

            # Check document metadata
            if "document_metadata" in content and content["document_metadata"]:
                metadata = content["document_metadata"]
                required_metadata = ["document_id", "source_filename", "ingestion_timestamp"]
                metadata_score = sum(1 for field in required_metadata if field in metadata and metadata[field])
                score += 0.25 * (metadata_score / len(required_metadata))

            return min(score / (total_fields + 1.0), 1.0)

        except Exception as e:
            logger.warning(f"Completeness score calculation failed: {e}")
            return 0.0

    def _calculate_accuracy_score(self, content: Dict[str, Any]) -> float:
        """Calculate accuracy score based on content quality indicators."""
        try:
            if "elements" not in content or not content["elements"]:
                return 0.0

            elements = content["elements"]
            if not isinstance(elements, list):
                return 0.0

            total_score = 0.0
            valid_elements = 0

            for element in elements:
                if not self._is_element_valid(element):
                    continue

                valid_elements += 1
                element_score = 0.0

                # Check element type validity
                if "type" in element and element["type"] in ["Title", "NarrativeText", "ListItem", "Table", "Image", "Formula"]:
                    element_score += 0.3

                # Check content presence
                if "content" in element and element["content"]:
                    element_score += 0.3

                # Check metadata structure
                if "metadata" in element and isinstance(element["metadata"], dict):
                    metadata = element["metadata"]
                    if "page_number" in metadata and metadata["page_number"]:
                        element_score += 0.2
                    if "coordinates" in metadata and metadata["coordinates"]:
                        element_score += 0.2

                total_score += element_score

            if valid_elements == 0:
                return 0.0

            return total_score / valid_elements

        except Exception as e:
            logger.warning(f"Accuracy score calculation failed: {e}")
            return 0.0

    def _is_element_valid(self, element: Dict[str, Any]) -> bool:
        """Check if an element has the basic required structure."""
        try:
            if not isinstance(element, dict):
                return False

            required_fields = ["element_id", "type", "content"]
            for field in required_fields:
                if field not in element:
                    return False

            return True

        except Exception:
            return False

    def _calculate_consistency_score(self, content: Dict[str, Any]) -> float:
        """Calculate consistency score based on content structure."""
        try:
            if "elements" not in content or not content["elements"]:
                return 0.0

            elements = content["elements"]
            if not isinstance(elements, list) or len(elements) < 2:
                return 1.0  # Single element is always consistent

            consistency_scores = []

            # Check element structure consistency
            for i in range(len(elements) - 1):
                current = elements[i]
                next_elem = elements[i + 1]

                if not (self._is_element_valid(current) and self._is_element_valid(next_elem)):
                    continue

                # Check metadata consistency
                current_meta = current.get("metadata", {})
                next_meta = next_elem.get("metadata", {})

                # Page number consistency
                if "page_number" in current_meta and "page_number" in next_meta:
                    if current_meta["page_number"] <= next_meta["page_number"]:
                        consistency_scores.append(1.0)
                    else:
                        consistency_scores.append(0.5)

                # Element type consistency (similar types should have similar structure)
                if current.get("type") == next_elem.get("type"):
                    consistency_scores.append(1.0)
                else:
                    consistency_scores.append(0.8)

            if not consistency_scores:
                return 0.5

            return sum(consistency_scores) / len(consistency_scores)

        except Exception as e:
            logger.warning(f"Consistency score calculation failed: {e}")
            return 0.0

    def _calculate_readability_score(self, content: Dict[str, Any]) -> float:
        """Calculate readability score based on text content quality."""
        try:
            if "elements" not in content or not content["elements"]:
                return 0.0

            elements = content["elements"]
            if not isinstance(elements, list):
                return 0.0

            total_score = 0.0
            text_elements = 0

            for element in elements:
                if not self._is_element_valid(element):
                    continue

                if element.get("type") in ["NarrativeText", "Title", "ListItem"]:
                    text_elements += 1
                    element_score = 0.0

                    content_text = element.get("content", "")
                    if isinstance(content_text, str):
                        # Text length check
                        if len(content_text) >= self.min_text_length:
                            element_score += 0.3
                        elif len(content_text) > 0:
                            element_score += 0.15

                        # Character quality check
                        if self._is_text_readable(content_text):
                            element_score += 0.4
                        else:
                            element_score += 0.2

                        # Language consistency check
                        if self._check_language_consistency(content_text):
                            element_score += 0.3
                        else:
                            element_score += 0.15

                    total_score += element_score

            if text_elements == 0:
                return 0.5  # No text elements to evaluate

            return total_score / text_elements

        except Exception as e:
            logger.warning(f"Readability score calculation failed: {e}")
            return 0.0

    def _is_text_readable(self, text: str) -> bool:
        """Check if text is readable and well-formed."""
        try:
            if not text or not isinstance(text, str):
                return False

            # Check for excessive special characters
            special_char_ratio = sum(1 for char in text if not char.isalnum() and not char.isspace()) / len(text)
            if special_char_ratio > 0.3:
                return False

            # Check for reasonable word length
            words = text.split()
            if not words:
                return False

            avg_word_length = sum(len(word) for word in words) / len(words)
            if avg_word_length > 15 or avg_word_length < 1:
                return False

            # Check for sentence structure
            sentences = text.split('.')
            if len(sentences) > 1:
                sentence_lengths = [len(sent.strip()) for sent in sentences if sent.strip()]
                if sentence_lengths:
                    avg_sentence_length = sum(sentence_lengths) / len(sentence_lengths)
                    if avg_sentence_length > 200 or avg_sentence_length < 5:
                        return False

            return True

        except Exception:
            return False

    def _check_language_consistency(self, text: str) -> bool:
        """Check if text has consistent language patterns."""
        try:
            if not text or not isinstance(text, str):
                return False

            # Simple Vietnamese character check
            vietnamese_chars = set('àáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ')
            text_chars = set(text.lower())
            
            vietnamese_count = len(text_chars.intersection(vietnamese_chars))
            total_chars = len([c for c in text if c.isalpha()])
            
            if total_chars == 0:
                return True  # No alphabetic characters to evaluate
            
            vietnamese_ratio = vietnamese_count / total_chars
            
            # If Vietnamese characters are present, they should be consistent
            if vietnamese_ratio > 0.1:  # More than 10% Vietnamese characters
                return vietnamese_ratio > 0.3  # Should be substantial if present
            
            return True

        except Exception:
            return False

    def _calculate_overall_score(self, scores: List[float]) -> float:
        """Calculate overall quality score from individual scores."""
        try:
            if not scores:
                return 0.0

            # Weight the scores (completeness and accuracy are more important)
            weights = [0.3, 0.3, 0.2, 0.2]  # completeness, accuracy, consistency, readability
            
            if len(scores) != len(weights):
                # If weights don't match, use equal weighting
                weights = [1.0 / len(scores)] * len(scores)

            weighted_sum = sum(score * weight for score, weight in zip(scores, weights))
            return min(weighted_sum, 1.0)

        except Exception as e:
            logger.warning(f"Overall score calculation failed: {e}")
            return 0.0

    def _calculate_confidence_level(self, content: Dict[str, Any]) -> float:
        """Calculate confidence level based on content richness."""
        try:
            confidence = 0.5  # Base confidence

            # Increase confidence based on content richness
            if "elements" in content and content["elements"]:
                elements = content["elements"]
                if isinstance(elements, list) and len(elements) > 0:
                    confidence += 0.2

                    # Check for diverse element types
                    element_types = set(elem.get("type", "") for elem in elements if self._is_element_valid(elem))
                    if len(element_types) > 1:
                        confidence += 0.1

                    # Check for rich metadata
                    rich_metadata_count = 0
                    for elem in elements:
                        if self._is_element_valid(elem):
                            metadata = elem.get("metadata", {})
                            if metadata.get("coordinates") and metadata.get("page_number"):
                                rich_metadata_count += 1
                    
                    if rich_metadata_count > 0:
                        confidence += 0.1 * (rich_metadata_count / len(elements))

            # Increase confidence for structured content
            if "document_metadata" in content and content["document_metadata"]:
                metadata = content["document_metadata"]
                if metadata.get("document_id") and metadata.get("ingestion_timestamp"):
                    confidence += 0.1

            return min(confidence, 1.0)

        except Exception as e:
            logger.warning(f"Confidence level calculation failed: {e}")
            return 0.5

    def is_content_valid(self, content: Dict[str, Any]) -> bool:
        """Check if content meets minimum quality requirements."""
        try:
            metrics = self.validate(content, Path("unknown"))
            return metrics.overall_score >= self.min_quality_score

        except Exception as e:
            logger.error(f"Content validation check failed: {e}")
            return False

    def get_validation_report(
        self, content: Dict[str, Any], file_path: Path
    ) -> Dict[str, Any]:
        """Get comprehensive validation report with recommendations."""
        try:
            metrics = self.validate(content, file_path)
            recommendations = self._generate_recommendations(metrics)

            return {
                "file_path": str(file_path),
                "validation_timestamp": self._get_current_timestamp(),
                "metrics": {
                    "overall_score": metrics.overall_score,
                    "completeness_score": metrics.completeness_score,
                    "accuracy_score": metrics.accuracy_score,
                    "consistency_score": metrics.consistency_score,
                    "readability_score": metrics.readability_score,
                    "confidence_level": metrics.confidence_level,
                },
                "recommendations": recommendations,
                "is_valid": metrics.overall_score >= self.min_quality_score,
            }

        except Exception as e:
            logger.error(f"Validation report generation failed: {e}")
            return {
                "file_path": str(file_path),
                "validation_timestamp": self._get_current_timestamp(),
                "error": str(e),
                "is_valid": False,
            }

    def _generate_recommendations(self, metrics: QualityMetrics) -> List[str]:
        """Generate improvement recommendations based on metrics."""
        recommendations = []

        if metrics.completeness_score < 0.7:
            recommendations.append(
                "Increase content completeness by ensuring all required fields are present"
            )

        if metrics.accuracy_score < 0.7:
            recommendations.append(
                "Improve content accuracy by ensuring proper element structure and metadata"
            )

        if metrics.consistency_score < 0.7:
            recommendations.append(
                "Enhance content consistency by maintaining uniform element structure"
            )

        if metrics.readability_score < 0.7:
            recommendations.append(
                "Improve text readability by ensuring proper formatting and language consistency"
            )

        if metrics.overall_score < 0.6:
            recommendations.append(
                "Overall quality is below acceptable threshold. Review all aspects of content structure."
            )
        elif metrics.overall_score >= 0.8:
            recommendations.append("Content meets quality standards")

        return recommendations
