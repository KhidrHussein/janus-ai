"""
Integration tests for the validation system.
"""
import json
import os
import shutil
import tempfile
from pathlib import Path
from typing import Dict, Any

import pytest

from janus.testing.test_case import TestCase
from janus.testing.test_runner import run_test_case
from janus.validation import OutputValidator

# Sample COBOL and Java code for testing
SAMPLE_COBOL = """
       IDENTIFICATION DIVISION.
       PROGRAM-ID. ADDNUMS.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  NUM1    PIC 9(5) VALUE 0.
       01  NUM2    PIC 9(5) VALUE 0.
       01  RESULT  PIC 9(6) VALUE 0.
       
       PROCEDURE DIVISION.
           ACCEPT NUM1 FROM ARGUMENT-VALUE
           ACCEPT NUM2 FROM ARGUMENT-VALUE
           COMPUTE RESULT = NUM1 + NUM2
           DISPLAY '{"result":' RESULT '}'
           STOP RUN.
"""

SAMPLE_JAVA = """
import com.google.gson.Gson;
import com.google.gson.JsonObject;

public class AddNums {
    public static void main(String[] args) {
        if (args.length < 1) {
            JsonObject error = new JsonObject();
            error.addProperty("error", "No input provided");
            System.out.println(new Gson().toJson(error));
            return;
        }
        
        try {
            // Parse input JSON
            String inputJson = args[0];
            JsonObject input = new Gson().fromJson(inputJson, JsonObject.class);
            
            // Get input values
            int num1 = input.get("num1").getAsInt();
            int num2 = input.get("num2").getAsInt();
            
            // Compute the result
            int result = num1 + num2;
            
            // Create a JSON object for the output
            JsonObject output = new JsonObject();
            output.addProperty("result", result);
            
            // Print the output JSON
            System.out.println(new Gson().toJson(output));
            
        } catch (Exception e) {
            JsonObject error = new JsonObject();
            error.addProperty("error", e.getMessage());
            System.out.println(new Gson().toJson(error));
        }
    }
}
"""

def create_test_environment() -> str:
    """Sets up a temporary directory with necessary test files."""
    # Create temp directory
    temp_dir = Path(tempfile.mkdtemp(prefix="janus_test_"))
    
    # Create test case directory structure
    test_cases_dir = temp_dir / "test_cases"
    test_cases_dir.mkdir(exist_ok=True)
    
    # Create test case files
    test_cases = [
        {
            "name": "test_addition_1",
            "input": {"num1": 5, "num2": 3},
            "expected_output": {"result": 8}
        },
        {
            "name": "test_addition_2",
            "input": {"num1": 10, "num2": 20},
            "expected_output": {"result": 30}
        }
    ]
    
    # Write test case files
    for i, test_case in enumerate(test_cases, 1):
        test_case_file = test_cases_dir / f"test_case_{i}.json"
        with open(test_case_file, "w") as f:
            json.dump(test_case, f, indent=2)
    
    # Create source files directory
    src_dir = temp_dir / "src"
    src_dir.mkdir(exist_ok=True)
    
    # Write Java source file
    java_file = src_dir / "AddNums.java"
    with open(java_file, "w") as f:
        f.write(SAMPLE_JAVA)
    
    # Write COBOL source file
    cobol_file = src_dir / "input.cob"
    with open(cobol_file, "w") as f:
        f.write(SAMPLE_COBOL)
    
    # Return the path to the test cases directory
    return str(test_cases_dir)


def test_validation_with_cobol_source():
    """Test validation with COBOL source file."""
    # Set up test environment
    test_cases_dir = create_test_environment()
    base_dir = Path(test_cases_dir).parent
    
    try:
        # Run the test with COBOL source validation
        result = run_test_case(
            test_dir=test_cases_dir,
            java_file=str(base_dir / "src" / "AddNums.java"),
            cobol_source=str(base_dir / "src" / "input.cob")
        )

        # Verify results
        assert result["validation_enabled"] is True
        assert result["passed"] == 2, f"Not all tests passed. Results: {result}"
        assert result["total"] == 2
        assert result["success_rate"] == 1.0

        # Check individual test results
        for test_result in result["tests"]:
            assert test_result["passed"] is True, f"Test {test_result.get('name')} failed: {test_result.get('error', '')}"
            
    finally:
        # Clean up
        shutil.rmtree(base_dir, ignore_errors=True)


def test_validation_without_cobol_source():
    """Test validation without COBOL source file."""
    # Set up test environment
    test_cases_dir = create_test_environment()
    base_dir = Path(test_cases_dir).parent
    
    try:
        # Run the test without COBOL source validation
        result = run_test_case(
            test_dir=test_cases_dir,
            java_file=str(base_dir / "src" / "AddNums.java"),
            cobol_source=None  # No COBOL source provided
        )

        # Verify results
        assert result["validation_enabled"] is False
        assert result["passed"] == 2, f"Not all tests passed. Results: {result}"
        assert result["total"] == 2
        assert result["success_rate"] == 1.0

        # Check individual test results
        for test_result in result["tests"]:
            assert test_result["passed"] is True, f"Test {test_result.get('name')} failed: {test_result.get('error', '')}"
            assert "validation_result" not in test_result
            
    finally:
        # Clean up
        shutil.rmtree(base_dir, ignore_errors=True)


def test_validation_with_nonexistent_cobol_source():
    """Test validation with non-existent COBOL source file."""
    # Set up test environment
    test_cases_dir = create_test_environment()
    base_dir = Path(test_cases_dir).parent
    
    try:
        # Run the test with a non-existent COBOL source
        result = run_test_case(
            test_dir=test_cases_dir,
            java_file=str(base_dir / "src" / "AddNums.java"),
            cobol_source=str(base_dir / "src" / "nonexistent.cob")  # Non-existent file
        )

        # Verify results
        assert result["validation_enabled"] is False
        assert result["passed"] == 2, f"Not all tests passed. Results: {result}"
        assert result["total"] == 2
        assert result["success_rate"] == 1.0

        # Check individual test results
        for test_result in result["tests"]:
            assert test_result["passed"] is True, f"Test {test_result.get('name')} failed: {test_result.get('error', '')}"
            assert "validation_result" not in test_result
            
    finally:
        # Clean up
        shutil.rmtree(base_dir, ignore_errors=True)