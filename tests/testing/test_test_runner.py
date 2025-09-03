"""
Test runner for COBOL to Java translation tests.
"""
from __future__ import annotations

import importlib
import importlib.util
import json
import logging
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Type, TypeVar, Union

from ..postprocessing import JavaPostProcessor
from .test_case import TestCase
from janus.validation import OutputValidator

logger = logging.getLogger(__name__)

class TestRunner:
    """Runs test cases against translated Java code."""
    
    def __init__(self, test_dir: Union[str, Path], temp_dir: Optional[Union[str, Path]] = None):
        """Initialize the test runner with a test directory.
        
        Args:
            test_dir: Directory containing the test case files
            temp_dir: Directory for temporary files (defaults to system temp)
        """
        self.test_dir = Path(test_dir)
        self.temp_dir = Path(temp_dir) if temp_dir else Path(tempfile.mkdtemp(prefix='janus_test_'))
        self.java_post_processor = JavaPostProcessor()
        
        # Ensure temp directory exists
        self.temp_dir.mkdir(parents=True, exist_ok=True)
    
    def _get_gson_path(self) -> str:
        """Get the path to the Gson library."""
        return str(Path(__file__).parent.parent.parent / 'lib' / 'gson.jar')

    def _compile_java(self, java_file: Path, classpath: str = ".") -> bool:
        """Compile a Java file."""
        try:
            subprocess.run(
                ["javac", "-cp", f"{self._get_gson_path()}:{classpath}", str(java_file)],
                check=True,
                capture_output=True,
                text=True
            )
            return True
        except subprocess.CalledProcessError as e:
            logger.error(f"Java compilation failed for {java_file}:\n{e.stderr}")
            return False

    def _run_java(self, java_class_name: str, input_json: str) -> Dict[str, Any]:
        """Run the compiled Java class with the given JSON input."""
        try:
            result = subprocess.run(
                ["java", "-cp", f"{self.temp_dir}:{self._get_gson_path()}", java_class_name, input_json],
                check=True,
                capture_output=True,
                text=True
            )
            return json.loads(result.stdout)
        except subprocess.CalledProcessError as e:
            logger.error(f"Java execution failed for {java_class_name}:\n{e.stderr}")
            return {"error": e.stderr}
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON output from Java program: {e}")
            return {"error": "JSONDecodeError"}

    def run_test_case(self, test_case: TestCase, java_class_name: str, cobol_source: Optional[Path]) -> Dict[str, Any]:
        """Run a single test case with an option for COBOL source validation."""
        result = {
            "name": test_case.name,
            "passed": False,
            "actual_output": None,
            "error": None
        }

        try:
            # Check for validation
            validation_enabled = False
            if cobol_source and cobol_source.exists():
                validation_enabled = True
                validator = OutputValidator()

            # Run Java program
            java_output = self._run_java(java_class_name, json.dumps(test_case.input))
            result["actual_output"] = java_output

            # Check for Java execution errors
            if "error" in java_output:
                result["error"] = java_output["error"]
                return result

            # Run validation if enabled
            if validation_enabled:
                validation_result = validator.validate(cobol_source, test_case)
                result["validation_result"] = validation_result.to_dict()
                result["passed"] = validation_result.passed
            else:
                # If validation is not enabled, rely on direct output comparison
                result["passed"] = (result["actual_output"] == test_case.expected_output)
            
        except Exception as e:
            logger.error(f"Error running test case {test_case.name}: {e}")
            result["error"] = str(e)
            
        return result


def load_test_cases(test_dir: Union[str, Path]) -> List[TestCase]:
    """Load test cases from JSON files in the test directory."""
    test_cases = []
    test_dir = Path(test_dir)
    for file_path in test_dir.glob("test_*.json"):
        with open(file_path, "r") as f:
            data = json.load(f)
            test_cases.append(TestCase.from_dict(data))
    return test_cases

def run_test_suite(test_dir: Union[str, Path], java_file: Union[str, Path], cobol_source: Optional[Union[str, Path]] = None) -> Dict[str, Any]:
    """Run a full test suite for a given Java file and optional COBOL source."""
    
    java_file = Path(java_file)
    cobol_path = Path(cobol_source) if cobol_source else None
    
    # Initialize the test runner
    runner = TestRunner(test_dir)
    
    # Copy the Java file to the temp directory
    temp_java_file = runner.temp_dir / java_file.name
    shutil.copy2(java_file, temp_java_file)
    
    # Process the Java file
    runner.java_post_processor.process_file(temp_java_file)
    
    # Compile the Java file
    if not runner._compile_java(temp_java_file):
        return {
            "error": "Compilation failed", 
            "tests": [],
            "validation_enabled": cobol_path is not None and cobol_path.exists()
        }
    
    # Get the Java class name from the file name
    class_name = java_file.stem
    
    # Load and run test cases
    test_cases = load_test_cases(test_dir)
    results = []
    
    for test_case in test_cases:
        result = runner.run_test_case(
            test_case=test_case,
            java_class_name=class_name,
            cobol_source=cobol_path
        )
        results.append(result)
    
    # Calculate summary
    passed = sum(1 for r in results if r.get('passed', False))
    total = len(results)
    validation_enabled = cobol_path is not None and cobol_path.exists()
    
    # Clean up
    shutil.rmtree(str(runner.temp_dir), ignore_errors=True)
    
    return {
        "passed": passed,
        "total": total,
        "success_rate": passed / total if total > 0 else 0,
        "validation_enabled": validation_enabled,
        "tests": results
    }