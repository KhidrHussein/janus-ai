"""
Output validation for translated code.

This module provides functionality to validate that translated Java code
behaves equivalently to the original COBOL code.
"""
from __future__ import annotations

__all__ = ['OutputValidator', 'ValidationResult', 'ValidationError']

from .validator import OutputValidator, ValidationResult, ValidationError
