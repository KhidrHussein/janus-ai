"""Confidence scoring for COBOL to Java translation."""
from typing import Dict, Any, List, Optional
import re
from enum import Enum, auto

class ConfidenceLevel(Enum):
    HIGH = auto()     # 0.9-1.0 - Direct mappings, simple types
    MEDIUM = auto()   # 0.7-0.89 - Simple control structures
    LOW = auto()      # <0.7 - Complex logic, requires LLM

class ConfidenceScorer:
    """Scores confidence in rule-based translation accuracy."""
    
    # Patterns for different confidence levels
    HIGH_CONFIDENCE_PATTERNS = [
        # Data division items
        r'\d{2}\s+[A-Z0-9-]+\s+PIC\s+[X9\(\)V,]+',
        # Simple MOVE statements
        r'MOVE\s+[A-Z0-9-]+\s+TO\s+[A-Z0-9-]+',
        # Simple arithmetic
        r'COMPUTE\s+[A-Z0-9-]+\s*=\s*[A-Z0-9-+\-*/()\s]+',
    ]
    
    MEDIUM_CONFIDENCE_PATTERNS = [
        # IF-ELSE statements
        r'IF\s+.+?\s+THEN\s*$',
        r'IF\s+.+?\s+THEN\s*\n',
        # Simple PERFORM loops
        r'PERFORM\s+VARYING\s+[A-Z0-9-]+\s+FROM\s+\d+\s+BY\s+\d+\s+UNTIL',
        # EVALUATE statements
        r'EVALUATE\s+[A-Z0-9-]+',
    ]
    
    LOW_CONFIDENCE_PATTERNS = [
        # File operations
        r'OPEN\s+INPUT|OUTPUT|I-O|EXTEND',
        r'READ\s+[A-Z0-9-]+\s+(AT\s+END|INVALID\s+KEY)',
        r'WRITE\s+[A-Z0-9-]+',
        r'CLOSE\s+[A-Z0-9-]+',
        # Database operations
        r'EXEC\s+SQL',
        # Complex string manipulations
        r'STRING\s+.*?\s+DELIMITED\s+BY',
        r'UNSTRING\s+[A-Z0-9-]+\s+DELIMITED\s+BY',
        # Complex control flow
        r'GOBACK',
        r'STOP\s+RUN',
    ]
    
    @classmethod
    def score_line(cls, line: str) -> float:
        """Score a single line of COBOL code.
        
        Args:
            line: A single line of COBOL code
            
        Returns:
            Confidence score between 0.0 and 1.0
        """
        line = line.strip().upper()
        if not line or line.startswith('*') or line.startswith('/*') or line.startswith('//'):
            return 1.0  # Comments are always high confidence
            
        # Check high confidence patterns
        for pattern in cls.HIGH_CONFIDENCE_PATTERNS:
            if re.search(pattern, line, re.IGNORECASE):
                return 0.95
                
        # Check medium confidence patterns
        for pattern in cls.MEDIUM_CONFIDENCE_PATTERNS:
            if re.search(pattern, line, re.IGNORECASE):
                return 0.8
                
        # Check low confidence patterns
        for pattern in cls.LOW_CONFIDENCE_PATTERNS:
            if re.search(pattern, line, re.IGNORECASE):
                return 0.5
                
        # Default to medium confidence for unknown patterns
        return 0.7
    
    @classmethod
    def should_use_llm(cls, code: str, confidence_threshold: float) -> bool:
        """Determine if we should use LLM for translation.
        
        Args:
            code: The COBOL code to analyze
            confidence_threshold: The minimum confidence score to use rule-based translation
            
        Returns:
            bool: True if LLM should be used, False otherwise
        """
        if not code.strip():
            return False
            
        # Check for patterns that absolutely require LLM
        llm_required_patterns = [
            r'EXEC\s+SQL',
            r'CALL\s+[\'"].*?[\'"]',
            r'CALL\s+[A-Z0-9-]+',
            r'COPY\s+[A-Z0-9-]+',
        ]
        
        for pattern in llm_required_patterns:
            if re.search(pattern, code, re.IGNORECASE | re.MULTILINE):
                return True
                
        # Otherwise use confidence score
        score_result = cls.score_code_block(code)
        return score_result['overall_score'] < confidence_threshold
        
    @classmethod
    def score_code_block(cls, code: str) -> Dict[str, Any]:
        """Score a block of COBOL code.
        
        Args:
            code: A string containing COBOL code
            
        Returns:
            Dict containing:
            - overall_score: Weighted average confidence score
            - line_scores: List of (line, score) tuples
            - confidence_level: Enum indicating confidence level
        """
        lines = code.split('\n')
        if not lines:
            return {
                'overall_score': 1.0,
                'line_scores': [],
                'confidence_level': ConfidenceLevel.HIGH
            }
            
        line_scores = []
        total_score = 0.0
        
        for line in lines:
            score = cls.score_line(line)
            line_scores.append((line, score))
            total_score += score
            
        avg_score = total_score / len(lines) if lines else 1.0
        
        # Determine confidence level
        if avg_score >= 0.9:
            confidence_level = ConfidenceLevel.HIGH
        elif avg_score >= 0.7:
            confidence_level = ConfidenceLevel.MEDIUM
        else:
            confidence_level = ConfidenceLevel.LOW
            
        return {
            'overall_score': avg_score,
            'line_scores': line_scores,
            'confidence_level': confidence_level
        }
    
    @classmethod
    def should_use_llm(cls, code: str, threshold: float = 0.7) -> bool:
        """Determine if LLM should be used for translation.
        
        Args:
            code: The COBOL code to evaluate
            threshold: Confidence threshold below which to use LLM
            
        Returns:
            bool: True if LLM should be used, False otherwise
        """
        if not code.strip():
            return False
            
        score_data = cls.score_code_block(code)
        return score_data['overall_score'] < threshold
