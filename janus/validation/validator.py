"""
Output validation implementation.

This module contains the core validation logic for comparing COBOL and Java program outputs.
"""
from __future__ import annotations

import json
import logging
import subprocess
from dataclasses import dataclass, field
from enum import Enum, auto
from pathlib import Path
from typing import Any, Dict, List, Optional, Type, TypeVar, Union

from ..testing import TestCase

logger = logging.getLogger(__name__)

class ValidationStatus(Enum):
    """Possible validation statuses."""
    PASSED = auto()
    FAILED = auto()
    ERROR = auto()
    SKIPPED = auto()

@dataclass
class ValidationResult:
    """Result of a validation operation."""
    status: ValidationStatus
    message: str = ""
    details: Dict[str, Any] = field(default_factory=dict)
    expected: Optional[Any] = None
    actual: Optional[Any] = None

    @property
    def passed(self) -> bool:
        """Return True if validation passed."""
        return self.status == ValidationStatus.PASSED

    @classmethod
    def success(cls, message: str = "", **details: Any) -> ValidationResult:
        """Create a successful validation result."""
        return cls(ValidationStatus.PASSED, message, details)

    @classmethod
    def failure(cls, message: str, expected: Any = None, actual: Any = None, **details: Any) -> ValidationResult:
        """Create a failed validation result."""
        return cls(ValidationStatus.FAILED, message, details, expected, actual)

    @classmethod
    def error(cls, message: str, exception: Optional[Exception] = None, **details: Any) -> ValidationResult:
        """Create an error validation result."""
        if exception:
            details['exception'] = str(exception)
        return cls(ValidationStatus.ERROR, message, details)

class ValidationError(Exception):
    """Exception raised when validation fails."""
    pass

class OutputValidator:
    """Validates that translated Java code behaves like the original COBOL."""
    
    def __init__(self, cobol_compiler: str = "cobc", java_home: Optional[str] = None):
        """Initialize the validator.
        
        Args:
            cobol_compiler: Path to the COBOL compiler (default: "cobc")
            java_home: Path to the Java home directory (default: None, uses system default)
        """
        self.cobol_compiler = cobol_compiler
        self.java_home = java_home
        self.java_env = None
        if java_home:
            self.java_env = {"JAVA_HOME": str(java_home), **dict(os.environ)}
    
    def validate(self, cobol_source: Path, java_source: Path, test_case: TestCase) -> ValidationResult:
        """Validate that the Java code behaves like the COBOL code for the given test case."""
        try:
            # Step 1: Compile both programs
            cobol_binary = self._compile_cobol(cobol_source)
            java_class = self._compile_java(java_source)
            
            # Step 2: Run both programs with test inputs
            cobol_result = self._run_cobol(cobol_binary, test_case.input)
            java_result = self._run_java(java_class, test_case.input)
            
            # Step 3: Compare outputs
            return self._compare_results(
                cobol_output=cobol_result,
                java_output=java_result,
                expected_output=test_case.expected_output
            )
            
        except Exception as e:
            return ValidationResult.error(
                f"Validation failed: {str(e)}",
                exception=e,
                cobol_source=str(cobol_source),
                java_source=str(java_source),
                test_case=test_case.name
            )
    
    def _compile_cobol(self, source: Path) -> Path:
        """Compile a COBOL source file and return the path to the binary."""
        output = source.with_suffix(".out")
        result = subprocess.run(
            [self.cobol_compiler, "-x", "-o", str(output), str(source)],
            capture_output=True,
            text=True
        )
        
        if result.returncode != 0:
            raise ValidationError(
                f"Failed to compile COBOL source: {result.stderr}"
            )
            
        return output
    
    def _compile_java(self, source: Path) -> str:
        """Compile a Java source file and return the class name."""
        result = subprocess.run(
            ["javac", str(source)],
            capture_output=True,
            text=True,
            cwd=str(source.parent)
        )
        
        if result.returncode != 0:
            raise ValidationError(
                f"Failed to compile Java source: {result.stderr}"
            )
            
        return source.stem  # Returns the class name
    
    def _run_cobol(self, binary: Path, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Run a compiled COBOL program with the given inputs."""
        # Convert inputs to environment variables
        env = {f"INPUT_{k.upper()}": str(v) for k, v in inputs.items()}
        
        result = subprocess.run(
            [str(binary)],
            capture_output=True,
            text=True,
            env={**os.environ, **env}
        )
        
        if result.returncode != 0:
            raise ValidationError(
                f"COBOL program failed with error: {result.stderr}"
            )
            
        # Parse output (assuming JSON format for now)
        try:
            return json.loads(result.stdout)
        except json.JSONDecodeError:
            # If not JSON, return the raw output
            return {"output": result.stdout.strip()}
    
    def _run_java(self, class_name: str, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Run a compiled Java program with the given inputs."""
        # Convert inputs to JSON
        input_json = json.dumps(inputs)
        
        result = subprocess.run(
            ["java", "-cp", ".", class_name, input_json],
            capture_output=True,
            text=True,
            env=self.java_env
        )
        
        if result.returncode != 0:
            raise ValidationError(
                f"Java program failed with error: {result.stderr}"
            )
            
        # Parse output (assuming JSON format)
        try:
            return json.loads(result.stdout)
        except json.JSONDecodeError:
            # If not JSON, return the raw output
            return {"output": result.stdout.strip()}
    
    def _compare_results(
        self,
        cobol_output: Dict[str, Any],
        java_output: Dict[str, Any],
        expected_output: Dict[str, Any]
    ) -> ValidationResult:
        """Compare COBOL and Java outputs with expected values."""
        # First, check if Java output matches expected output
        for key, expected_value in expected_output.items():
            if key not in java_output:
                return ValidationResult.failure(
                    f"Missing expected output field: {key}",
                    expected=expected_value,
                    actual=None
                )
                
            if java_output[key] != expected_value:
                return ValidationResult.failure(
                    f"Output mismatch for field '{key}'",
                    expected=expected_value,
                    actual=java_output[key]
                )
        
        # Then check if COBOL and Java outputs match
        for key, cobol_value in cobol_output.items():
            if key not in java_output:
                return ValidationResult.failure(
                    f"Java output missing field present in COBOL output: {key}",
                    expected=cobol_value,
                    actual=None
                )
                
            if cobol_value != java_output.get(key):
                return ValidationResult.failure(
                    f"COBOL and Java outputs differ for field '{key}'",
                    expected=cobol_value,
                    actual=java_output[key]
                )
        
        # If we get here, all validations passed
        return ValidationResult.success("Output validation passed")
