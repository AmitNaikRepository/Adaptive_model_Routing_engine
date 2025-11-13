"""
Complexity analyzer for intelligent query routing.
Analyzes queries based on context length, reasoning complexity, and sensitivity.
"""
import re
from typing import Dict, Tuple, Optional
from enum import Enum
import tiktoken

from app.core.config import settings


class ModelChoice(str, Enum):
    """Available model choices."""
    MIXTRAL = "mixtral-8x7b-32768"
    LLAMA_70B = "llama-3.1-70b-versatile"
    LLAMA_8B = "llama-3.1-8b-instant"


class SensitivityType(str, Enum):
    """Types of sensitive content."""
    PII = "pii"
    LEGAL = "legal"
    MEDICAL = "medical"
    FINANCIAL = "financial"
    NONE = "none"


class ComplexityAnalyzer:
    """Analyzes query complexity to determine optimal model routing."""

    def __init__(self):
        """Initialize the complexity analyzer."""
        self.tokenizer = tiktoken.get_encoding("cl100k_base")

        # Patterns for complexity detection
        self.math_patterns = [
            r'\b(?:calculate|compute|solve|equation|integral|derivative|formula)\b',
            r'\b(?:mathematics|algebra|calculus|geometry|trigonometry)\b',
            r'[∫∑∏√±×÷≠≤≥∞]',
            r'\d+\s*[\+\-\*/\^]\s*\d+',
        ]

        self.logic_patterns = [
            r'\b(?:if.*then|therefore|thus|hence|consequently)\b',
            r'\b(?:analyze|reasoning|deduce|infer|conclude)\b',
            r'\b(?:compare|contrast|evaluate|assess|determine)\b',
            r'\b(?:multi-step|complex|intricate|sophisticated)\b',
        ]

        self.code_patterns = [
            r'```[\s\S]*?```',
            r'\b(?:function|class|algorithm|implementation|refactor)\b',
            r'\b(?:debug|optimize|architecture|design pattern)\b',
        ]

        # Patterns for sensitivity detection
        self.pii_patterns = [
            r'\b\d{3}-\d{2}-\d{4}\b',  # SSN
            r'\b[A-Z]{2}\d{6,8}\b',  # Passport
            r'\b(?:credit card|ssn|social security|driver\'?s? license)\b',
            r'\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b',  # Credit card
        ]

        self.medical_patterns = [
            r'\b(?:diagnosis|prescription|medication|treatment|patient)\b',
            r'\b(?:medical record|health condition|symptoms|disease)\b',
            r'\b(?:HIPAA|medical history|healthcare)\b',
        ]

        self.legal_patterns = [
            r'\b(?:contract|lawsuit|litigation|legal advice|attorney)\b',
            r'\b(?:copyright|trademark|patent|intellectual property)\b',
            r'\b(?:confidential|privileged|NDA|non-disclosure)\b',
        ]

        self.financial_patterns = [
            r'\b(?:bank account|routing number|investment|portfolio)\b',
            r'\b(?:tax return|financial statement|balance sheet)\b',
            r'\b(?:confidential.*financial|insider trading)\b',
        ]

    def count_tokens(self, text: str) -> int:
        """Count tokens in text using tiktoken."""
        try:
            return len(self.tokenizer.encode(text))
        except Exception:
            # Fallback to rough estimation
            return len(text.split()) * 1.3

    def detect_reasoning_complexity(self, text: str) -> float:
        """
        Detect reasoning complexity based on patterns.
        Returns a score from 0 to 1.
        """
        text_lower = text.lower()
        score = 0.0
        max_score = 0.0

        # Check for mathematical content (0.3 weight)
        math_matches = sum(
            bool(re.search(pattern, text_lower, re.IGNORECASE))
            for pattern in self.math_patterns
        )
        score += min(math_matches / len(self.math_patterns), 1.0) * 0.3
        max_score += 0.3

        # Check for logical reasoning (0.3 weight)
        logic_matches = sum(
            bool(re.search(pattern, text_lower, re.IGNORECASE))
            for pattern in self.logic_patterns
        )
        score += min(logic_matches / len(self.logic_patterns), 1.0) * 0.3
        max_score += 0.3

        # Check for code/technical content (0.2 weight)
        code_matches = sum(
            bool(re.search(pattern, text, re.IGNORECASE))
            for pattern in self.code_patterns
        )
        score += min(code_matches / len(self.code_patterns), 1.0) * 0.2
        max_score += 0.2

        # Sentence complexity (0.2 weight)
        sentences = re.split(r'[.!?]+', text)
        if sentences:
            avg_sentence_length = sum(len(s.split()) for s in sentences) / len(sentences)
            # Normalize: 30+ words per sentence = complex
            sentence_score = min(avg_sentence_length / 30, 1.0) * 0.2
            score += sentence_score
            max_score += 0.2

        return score / max_score if max_score > 0 else 0.0

    def detect_sensitivity(self, text: str) -> Tuple[bool, Optional[SensitivityType]]:
        """
        Detect sensitive content that requires premium model.
        Returns (is_sensitive, sensitivity_type).
        """
        text_lower = text.lower()

        # Check PII
        for pattern in self.pii_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                return True, SensitivityType.PII

        # Check medical
        medical_matches = sum(
            bool(re.search(pattern, text_lower))
            for pattern in self.medical_patterns
        )
        if medical_matches >= 2:
            return True, SensitivityType.MEDICAL

        # Check legal
        legal_matches = sum(
            bool(re.search(pattern, text_lower))
            for pattern in self.legal_patterns
        )
        if legal_matches >= 2:
            return True, SensitivityType.LEGAL

        # Check financial
        financial_matches = sum(
            bool(re.search(pattern, text_lower))
            for pattern in self.financial_patterns
        )
        if financial_matches >= 2:
            return True, SensitivityType.FINANCIAL

        return False, SensitivityType.NONE

    def analyze_query(self, query: str) -> Dict:
        """
        Comprehensive query analysis.
        Returns detailed analysis results.
        """
        # Count tokens
        token_count = self.count_tokens(query)

        # Detect complexity
        complexity_score = self.detect_reasoning_complexity(query)

        # Detect sensitivity
        is_sensitive, sensitivity_type = self.detect_sensitivity(query)

        # Calculate overall complexity
        # Factors: token count (40%), reasoning (40%), sensitivity (20%)
        token_factor = min(token_count / settings.token_threshold_high, 1.0) * 0.4
        reasoning_factor = complexity_score * 0.4
        sensitivity_factor = 0.2 if is_sensitive else 0.0

        overall_complexity = token_factor + reasoning_factor + sensitivity_factor

        return {
            "token_count": token_count,
            "complexity_score": complexity_score,
            "overall_complexity": overall_complexity,
            "is_sensitive": is_sensitive,
            "sensitivity_type": sensitivity_type.value,
            "factors": {
                "token_factor": token_factor,
                "reasoning_factor": reasoning_factor,
                "sensitivity_factor": sensitivity_factor,
            }
        }

    def route_to_model(self, query: str) -> Tuple[ModelChoice, Dict]:
        """
        Determine the optimal model based on query analysis.
        Returns (model_choice, analysis_details).
        """
        analysis = self.analyze_query(query)

        # Route based on complexity and sensitivity
        if analysis["is_sensitive"]:
            # Sensitive content → Mixtral (premium model)
            model = ModelChoice.MIXTRAL
            reason = f"Sensitive content detected: {analysis['sensitivity_type']}"
        elif analysis["overall_complexity"] >= settings.complexity_threshold_high:
            # High complexity → Mixtral
            model = ModelChoice.MIXTRAL
            reason = "High complexity query"
        elif analysis["overall_complexity"] >= settings.complexity_threshold_medium:
            # Medium complexity → Llama 70B
            model = ModelChoice.LLAMA_70B
            reason = "Medium complexity query"
        else:
            # Low complexity → Llama 8B
            model = ModelChoice.LLAMA_8B
            reason = "Simple query"

        analysis["selected_model"] = model.value
        analysis["routing_reason"] = reason

        return model, analysis


# Global analyzer instance
complexity_analyzer = ComplexityAnalyzer()
