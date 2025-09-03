""
Tests for the output validation functionality.
"""
import os
import pytest
from pathlib import Path
from unittest.mock import patch, MagicMock

from janus.validation import OutputValidator, ValidationResult, ValidationStatus
from janus.testing import TestCase

class TestOutputValidator:
    """Tests for the OutputValidator class."""
    
    @pytest.fixture
    def validator(self):
        """Create a validator instance for testing."""
        return OutputValidator()
    
    @pytest.fixture
    def sample_test_case(self, tmp_path):
        """Create a sample test case with input and expected output."""
        return TestCase(
            name="test_addition",
            input={"a": 5, "b": 3},
            expected_output={"result": 8}
        )
    
    @patch('subprocess.run')
    def test_validate_success(self, mock_run, validator, sample_test_case, tmp_path):
        """Test successful validation of equivalent COBOL and Java programs."""
        # Setup
        cobol_source = tmp_path / "test.cob"
        java_source = tmp_path / "Test.java"
        
        # Mock subprocess.run to return success and sample outputs
        mock_run.return_value.stdout = '{"result": 8}'
        mock_run.return_value.stderr = ''
        mock_run.return_value.returncode = 0
        
        # Test
        result = validator.validate(cobol_source, java_source, sample_test_case)
        
        # Verify
        assert result.passed
        assert result.status == ValidationStatus.PASSED
        assert "passed" in result.message.lower()
    
    @patch('subprocess.run')
    def test_validate_failure(self, mock_run, validator, sample_test_case, tmp_path):
        """Test validation failure when outputs don't match."""
        # Setup
        cobol_source = tmp_path / "test.cob"
        java_source = tmp_path / "Test.java"
        
        # Mock COBOL and Java to return different results
        def mock_run_side_effect(*args, **kwargs):
            mock_result = MagicMock()
            mock_result.returncode = 0
            mock_result.stderr = ''
            
            # COBOL returns 8 (5 + 3)
            if 'cobc' in args[0]:
                mock_result.stdout = '{"result": 8}'
            # Java returns 7 (5 + 2)
            elif 'java' in args[0]:
                mock_result.stdout = '{"result": 7}'
            # Compilation commands
            else:
                mock_result.stdout = ''
                
            return mock_result
            
        mock_run.side_effect = mock_run_side_effect
        
        # Test
        result = validator.validate(cobol_source, java_source, sample_test_case)
        
        # Verify
        assert not result.passed
        assert result.status == ValidationStatus.FAILED
        assert "differ" in result.message or "mismatch" in result.message
        assert result.expected == 8
        assert result.actual == 7
    
    def test_compile_error(self, validator, sample_test_case, tmp_path):
        """Test handling of compilation errors."""
        # Setup
        cobol_source = tmp_path / "test.cob"
        java_source = tmp_path / "Test.java"
        
        # Create empty files that will fail to compile
        cobol_source.write_text("INVALID COBOL")
        java_source.write_text("INVALID JAVA")
        
        # Test and verify
        with pytest.raises(Exception):
            validator.validate(cobol_source, java_source, sample_test_case)
    
    @patch('subprocess.run')
    def test_compare_results(self, mock_run, validator):
        """Test the result comparison logic."""
        # Identical outputs
        result = validator._compare_results(
            {"a": 1, "b": 2},
            {"a": 1, "b": 2},
            {"a": 1}
        )
        assert result.passed
        
        # Mismatched values
        result = validator._compare_results(
            {"a": 1, "b": 2},
            {"a": 1, "b": 3},  # b is different
            {"a": 1}
        )
        assert not result.passed
        assert "differ" in result.message
        
        # Missing field
        result = validator._compare_results(
            {"a": 1, "b": 2},
            {"a": 1},  # Missing b
            {"a": 1}
        )
        assert not result.passed
        assert "missing" in result.message.lower()

class TestValidationResult:
    """Tests for the ValidationResult class."""
    
    def test_success_factory(self):
        """Test creating a successful validation result."""
        result = ValidationResult.success("Test passed", extra_info=123)
        assert result.passed
        assert result.status == ValidationStatus.PASSED
        assert "Test passed" in result.message
        assert result.details["extra_info"] == 123
    
    def test_failure_factory(self):
        """Test creating a failed validation result."""
        result = ValidationResult.failure(
            "Test failed",
            expected=42,
            actual=43,
            extra_info="context"
        )
        assert not result.passed
        assert result.status == ValidationStatus.FAILED
        assert result.expected == 42
        assert result.actual == 43
        assert result.details["extra_info"] == "context"
    
    def test_error_factory(self):
        """Test creating an error validation result."""
        try:
            1/0
        except Exception as e:
            result = ValidationResult.error("Test error", exception=e)
            
        assert not result.passed
        assert result.status == ValidationStatus.ERROR
        assert "division by zero" in result.details["exception"]
