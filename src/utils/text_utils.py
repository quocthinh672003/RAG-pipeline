"""
Enhanced text processing utilities for document parsing.
"""

import uuid
import re
import logging
from typing import List, Dict, Any
from collections import Counter

logger = logging.getLogger(__name__)


def generate_element_id() -> str:
    """Generate a unique element ID."""
    return f"elem_{uuid.uuid4().hex[:8]}"


def clean_text(text: str) -> str:
    """Clean and normalize text content."""
    if not text:
        return ""

    # Remove excessive whitespace
    text = re.sub(r"\s+", " ", text)

    # Remove control characters
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]", "", text)

    # Normalize quotes and dashes
    text = text.replace('"', '"').replace('"', '"')
    text = text.replace(""", "'").replace(""", "'")
    text = text.replace("–", "-").replace("—", "-")

    # Remove page numbers and headers/footers
    text = re.sub(r"^\s*\d+\s*$", "", text, flags=re.MULTILINE)

    # Remove digital signature artifacts
    text = re.sub(
        r"Digitally signed by.*?$", "", text, flags=re.MULTILINE | re.IGNORECASE
    )

    return text.strip()


def split_text_into_chunks(
    text: str, max_chunk_size: int = 1500, overlap: int = 200
) -> List[str]:
    """Split text into overlapping chunks for better processing."""
    if not text:
        return []

    # Clean text first
    text = clean_text(text)

    if len(text) <= max_chunk_size:
        return [text] if text else []

    chunks = []
    start = 0

    while start < len(text):
        end = start + max_chunk_size

        # Try to break at sentence boundary
        if end < len(text):
            # Look for sentence endings within last 300 characters
            for i in range(end, max(start, end - 300), -1):
                if text[i] in ".!?":
                    end = i + 1
                    break
            else:
                # If no sentence ending, try paragraph break
                for i in range(end, max(start, end - 200), -1):
                    if text[i] == "\n":
                        end = i + 1
                        break

        chunk = text[start:end].strip()
        if chunk and len(chunk) > 50:  # Minimum meaningful chunk
            chunks.append(chunk)

        # Move start position with overlap
        start = end - overlap
        if start >= len(text):
            break

    return chunks


def detect_language(text: str) -> str:
    """Detect language of text content."""
    if not text:
        return "en"

    # Simple language detection based on character patterns
    vietnamese_chars = len(
        re.findall(
            r"[àáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ]",
            text,
            re.IGNORECASE,
        )
    )
    total_chars = len(
        re.findall(
            r"[a-zA-Zàáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ]",
            text,
            re.IGNORECASE,
        )
    )

    if total_chars > 0 and vietnamese_chars / total_chars > 0.1:
        return "vi"

    return "en"


def extract_structured_content(text: str) -> Dict[str, Any]:
    """Extract structured content from text."""
    result = {
        "titles": [],
        "paragraphs": [],
        "lists": [],
        "tables": [],
        "numbers": [],
        "dates": [],
    }

    if not text:
        return result

    lines = text.split("\n")

    for line in lines:
        line = line.strip()
        if not line:
            continue

        # Detect titles (short lines with capital letters)
        if len(line) < 100 and re.match(
            r"^[A-ZÀÁẠẢÃÂẦẤẬẨẪĂẰẮẶẲẴÈÉẸẺẼÊỀẾỆỂỄÌÍỊỈĨÒÓỌỎÕÔỒỐỘỔỖƠỜỚỢỞỠÙÚỤỦŨƯỪỨỰỬỮỲÝỴỶỸĐ\s\d\.\-:]+$",
            line,
        ):
            result["titles"].append(line)

        # Detect lists
        elif re.match(r"^[\d\-•\*]\s+", line):
            result["lists"].append(line)

        # Detect numbers
        elif re.search(r"\d+", line):
            numbers = re.findall(r"\d+(?:\.\d+)?", line)
            result["numbers"].extend(numbers)

        # Detect dates
        elif re.search(r"\d{1,2}[/\-]\d{1,2}[/\-]\d{2,4}", line):
            dates = re.findall(r"\d{1,2}[/\-]\d{1,2}[/\-]\d{2,4}", line)
            result["dates"].extend(dates)

        # Regular paragraphs
        elif len(line) > 20:
            result["paragraphs"].append(line)

    return result


def calculate_text_quality(text: str) -> float:
    """Calculate text quality score (0-1)."""
    if not text:
        return 0.0

    score = 0.0

    # Length score
    if len(text) > 100:
        score += 0.2
    elif len(text) > 50:
        score += 0.1

    # Character diversity score
    unique_chars = len(set(text.lower()))
    if unique_chars > 20:
        score += 0.2
    elif unique_chars > 10:
        score += 0.1

    # Word count score
    words = text.split()
    if len(words) > 20:
        score += 0.2
    elif len(words) > 10:
        score += 0.1

    # Sentence structure score
    sentences = re.split(r"[.!?]+", text)
    if len(sentences) > 2:
        score += 0.2
    elif len(sentences) > 1:
        score += 0.1

    # No excessive whitespace score
    if not re.search(r"\s{3,}", text):
        score += 0.1

    # No excessive punctuation score
    if not re.search(r"[.!?]{3,}", text):
        score += 0.1

    return min(score, 1.0)


def merge_similar_chunks(
    chunks: List[str], similarity_threshold: float = 0.8
) -> List[str]:
    """Merge similar text chunks to reduce redundancy."""
    if len(chunks) <= 1:
        return chunks

    merged = []
    used = set()

    for i, chunk1 in enumerate(chunks):
        if i in used:
            continue

        current_chunk = chunk1
        used.add(i)

        for j, chunk2 in enumerate(chunks[i + 1 :], i + 1):
            if j in used:
                continue

            # Calculate similarity
            similarity = calculate_text_similarity(current_chunk, chunk2)

            if similarity > similarity_threshold:
                # Merge chunks
                current_chunk = merge_text_chunks(current_chunk, chunk2)
                used.add(j)

        merged.append(current_chunk)

    return merged


def calculate_text_similarity(text1: str, text2: str) -> float:
    """Calculate similarity between two text strings."""
    if not text1 or not text2:
        return 0.0

    # Convert to sets of words
    words1 = set(text1.lower().split())
    words2 = set(text2.lower().split())

    if not words1 or not words2:
        return 0.0

    # Jaccard similarity
    intersection = len(words1.intersection(words2))
    union = len(words1.union(words2))

    return intersection / union if union > 0 else 0.0


def merge_text_chunks(chunk1: str, chunk2: str) -> str:
    """Merge two text chunks intelligently."""
    if not chunk1:
        return chunk2
    if not chunk2:
        return chunk1

    # Find overlap
    words1 = chunk1.split()
    words2 = chunk2.split()

    # Find common ending/beginning
    for i in range(min(len(words1), len(words2)), 0, -1):
        if words1[-i:] == words2[:i]:
            return chunk1 + " " + " ".join(words2[i:])

    # No overlap found, just concatenate
    return chunk1 + " " + chunk2


def extract_keywords(text: str, max_keywords: int = 10) -> List[str]:
    """Extract keywords from text."""
    if not text:
        return []

    # Remove common words
    stop_words = {
        "the",
        "a",
        "an",
        "and",
        "or",
        "but",
        "in",
        "on",
        "at",
        "to",
        "for",
        "of",
        "with",
        "by",
        "của",
        "và",
        "hoặc",
        "nhưng",
        "trong",
        "trên",
        "tại",
        "đến",
        "cho",
        "của",
        "với",
        "bởi",
        "là",
        "có",
        "được",
        "này",
        "kia",
        "đó",
        "đây",
        "ấy",
        "nọ",
        "kìa",
    }

    # Extract words
    words = re.findall(
        r"\b[a-zA-Zàáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ]+\b",
        text.lower(),
    )

    # Filter and count
    word_counts = Counter(
        word for word in words if word not in stop_words and len(word) > 2
    )

    return [word for word, count in word_counts.most_common(max_keywords)]
