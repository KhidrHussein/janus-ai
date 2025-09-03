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
            # Include Gson in the classpath for compilation
            gson_path = self._get_gson_path()
            full_classpath = f"{classpath};{gson_path}" if classpath != "." else gson_path
            
            result = subprocess.run(
                ["javac", "-cp", full_classpath, str(java_file)],
                capture_output=True,
                text=True,
                cwd=str(self.temp_dir)
            )
            if result.returncode != 0:
                logger.error(f"Compilation failed: {result.stderr}")
                return False
            return True
        except Exception as e:
            logger.error(f"Error compiling Java code: {e}")
            return False
    
    def _run_java(self, class_name: str, input_data: Dict[str, Any], classpath: str = ".") -> Dict[str, Any]:
        """Run a Java class with input data and capture its output."""
        try:
            # Convert input data to JSON string
            input_json = json.dumps(input_data)
            
            # Get the path to the Gson library
            gson_path = str(Path(__file__).parent.parent.parent / 'lib' / 'gson.jar')
            
            # Prepare classpath with Gson library
            full_classpath = f".;{gson_path}"
            if classpath != ".":
                full_classpath = f"{classpath};{full_classpath}"
            
            # Run Java with input as command line argument
            result = subprocess.run(
                ["java", "-cp", full_classpath, class_name, input_json],
                capture_output=True,
                text=True,
                cwd=str(self.temp_dir)
            )
            
            # Parse the output as JSON
            try:
                output = json.loads(result.stdout)
                if 'error' in output:
                    return {"error": output['error'], "output": result.stdout, "stderr": result.stderr}
                return output
            except json.JSONDecodeError as e:
                return {
                    "error": f"Failed to parse Java output: {e}",
                    "output": result.stdout,
                    "stderr": result.stderr
                }
                
        except Exception as e:
            logger.error(f"Error running Java code: {e}")
            return {"error": str(e)}
    
    def _load_java_class(self, class_name: str, classpath: str = ".") -> Any:
        """Dynamically load a Java class using JPype."""
        try:
            import jpype
            import jpype.imports
            
            if not jpype.isJVMStarted():
                jpype.startJVM(classpath=[classpath])
            
            # Convert package/class name to Java format
            java_class = jpype.JClass(class_name)
            return java_class
            
        except ImportError:
            logger.warning("JPype not available, falling back to subprocess")
            return None
    
    def run_test_case(self, test_case: TestCase, java_class_name: str, cobol_source: Optional[Path] = None) -> Dict[str, Any]:
        """Run a single test case against the translated Java code.
        
        Args:
            test_case: The test case to run
            java_class_name: Name of the Java class to test
            cobol_source: Optional path to the original COBOL source for validation
            
        Returns:
            Dictionary containing test results
        """
        result = {
            "name": test_case.name,
            "passed": False,
            "error": None,
            "actual_output": None,
            "validation_result": None
        }
        
        try:
            # Prepare input data for Java program
            input_data = {}
            for key, value in test_case.input.items():
                # Convert Python naming convention (snake_case) to Java (camelCase)
                java_key = key[0].lower() + key[1:]
                input_data[java_key] = value
            
            # Run the Java program with input data
            output = self._run_java(java_class_name, input_data, str(self.temp_dir))
            
            if 'error' in output:
                result['error'] = output['error']
                return result
                
            # Store the actual output
            result['actual_output'] = output
            
            # If we have the COBOL source, run validation
            if cobol_source and cobol_source.exists():
                validator = OutputValidator()
                java_source = self.temp_dir / f"{java_class_name}.java"
                
                # Run the validation
                validation_result = validator.validate(
                    cobol_source=cobol_source,
                    java_source=java_source,
                    test_case=test_case
                )
                
                result['validation_result'] = {
                    'status': validation_result.status.name,
                    'message': validation_result.message,
                    'details': validation_result.details
                }
                
                # If validation failed, mark test as failed
                if not validation_result.passed:
                    result['error'] = f"Validation failed: {validation_result.message}"
                    return result
            
            # If no COBOL source or validation passed, check basic output
            for key, expected_value in test_case.expected_output.items():
                java_key = key[0].lower() + key[1:]
                if java_key not in output:
                    result['error'] = f"Missing expected output field: {java_key}"
                    return result
                
                if output[java_key] != expected_value:
                    result['error'] = (
                        f"Output mismatch for field '{java_key}': "
                        f"expected {expected_value} (type {type(expected_value)}), "
                        f"got {output[java_key]} (type {type(output[java_key])})"
                    )
                    return result
            
            # If we got here, the test passed
            result['passed'] = True
            
        except Exception as e:
            result["error"] = str(e)
            logger.error(f"Error running test case {test_case.name}: {e}")
        
        return result
    
    def _verify_output(self, expected: Dict[str, Any], actual: Dict[str, Any]) -> bool:
        """Verify that the actual output matches the expected output."""
        if not isinstance(actual, dict):
            return False
            
        for key, expected_value in expected.items():
            if key not in actual:
                return False
            if actual[key] != expected_value:
                return False
                
        return True

def load_test_cases(test_dir: Union[str, Path]) -> List[TestCase]:
    """Load test cases from a test directory."""
    test_dir = Path(test_dir)
    test_cases_file = test_dir / "test_cases.json"
    
    if not test_cases_file.exists():
        raise FileNotFoundError(f"Test cases file not found: {test_cases_file}")
    
    with open(test_cases_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    return [TestCase.from_dict(tc) for tc in data.get('test_cases', [])]

def run_test_case(test_dir: Union[str, Path], java_file: Union[str, Path], 
                 cobol_source: Optional[Union[str, Path]] = None) -> Dict[str, Any]:
    """Run all test cases for a given Java file with optional COBOL source validation.
    
    Args:
        test_dir: Directory containing the test case files
        java_file: Path to the Java file to test
        cobol_source: Optional path to the original COBOL source file for validation
        
    Returns:
        Dictionary with test results including validation status
    """
    test_dir = Path(test_dir)
    java_file = Path(java_file)
    cobol_path = Path(cobol_source) if cobol_source else None
    
    # Set up the test runner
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
        "tests": results,
        "validation_enabled": validation_enabled,
        "cobol_source": str(cobol_path) if cobol_path else None
    }
