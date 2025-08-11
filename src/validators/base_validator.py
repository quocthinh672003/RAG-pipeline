import logging
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Dict, Any, List

logger = logging.getLogger(__name__)


class BaseValidator(ABC):
    """Base class for all validators in the parsing system."""

    def __init__(self):
        """Initialize the base validator."""
        self.min_quality_score = 0.7
        self.validation_history = []

    @abstractmethod
    def validate(self, content: Dict[str, Any], file_path: str) -> Any:
        """Validate content and return validation results."""
        pass

    def _get_current_timestamp(self) -> str:
        """Get current timestamp in ISO format."""
        return datetime.now().isoformat()

    def _log_validation(self, file_path: str, success: bool, score: float = 0.0):
        """Log validation attempt."""
        log_entry = {
            "timestamp": self._get_current_timestamp(),
            "file_path": file_path,
            "success": success,
            "score": score
        }
        self.validation_history.append(log_entry)
        
        if success:
            logger.info(f"Validation successful for {file_path} (Score: {score:.3f})")
        else:
            logger.warning(f"Validation failed for {file_path} (Score: {score:.3f})")

    def get_validation_history(self) -> List[Dict[str, Any]]:
        """Get validation history."""
        return self.validation_history.copy()

    def clear_validation_history(self):
        """Clear validation history."""
        self.validation_history.clear()

    def get_validation_stats(self) -> Dict[str, Any]:
        """Get validation statistics."""
        if not self.validation_history:
            return {
                "total_validations": 0,
                "successful_validations": 0,
                "failed_validations": 0,
                "average_score": 0.0
            }

        total = len(self.validation_history)
        successful = sum(1 for entry in self.validation_history if entry["success"])
        failed = total - successful
        scores = [entry["score"] for entry in self.validation_history if entry["score"] > 0]
        avg_score = sum(scores) / len(scores) if scores else 0.0

        return {
            "total_validations": total,
            "successful_validations": successful,
            "failed_validations": failed,
            "average_score": round(avg_score, 3)
        } 