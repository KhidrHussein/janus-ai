"""
COBOL Parser Module

This module provides functionality to parse COBOL source code and extract
structural information, symbols, and other relevant data.
"""

from .cobol_parser import (
    COBOLParser,
    parse_cobol_file,
    parse_cobol_string
)

__all__ = [
    'COBOLParser',
    'parse_cobol_file',
    'parse_cobol_string'
]
