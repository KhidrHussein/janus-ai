"""
Post-processing module for Java code generation.

This module provides functionality to clean up, format, and improve generated Java code.
"""
from __future__ import annotations

__all__ = ['JavaPostProcessor', 'process_java_file', 'process_java_directory']

from .java_processor import JavaPostProcessor, process_java_file, process_java_directory
