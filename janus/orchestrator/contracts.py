"""
Data models and contracts for the COBOL to Java translation workflow.
"""
from __future__ import annotations

from enum import Enum
from typing import Dict, List, Optional, Any, Union, Set, Tuple
from pydantic import BaseModel, Field
from pathlib import Path
from datetime import datetime
import uuid

class FileType(str, Enum):
    """Types of files in a COBOL project."""
    PROGRAM = "program"
    COPYBOOK = "copybook"
    JCL = "jcl"
    OTHER = "other"

class ChunkType(str, Enum):
    """Types of code chunks for translation."""
    DATA_DIVISION = "data_division"
    PROCEDURE_DIVISION = "procedure_division"
    WORKING_STORAGE = "working_storage"
    LINKAGE_SECTION = "linkage_section"
    FILE_SECTION = "file_section"
    PARAGRAPH = "paragraph"
    SECTION = "section"
    COPYBOOK = "copybook"
    OTHER = "other"

class TranslationStatus(str, Enum):
    """Status of a translation task."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class FileEntry(BaseModel):
    """Represents a file in the project."""
    path: str = Field(..., description="Relative path from project root")
    type: FileType = Field(..., description="Type of the file")
    hash: str = Field(..., description="SHA-256 hash of file contents")
    encoding: str = Field("cp037", description="File encoding")

class ProjectSnapshot(BaseModel):
    """Snapshot of a COBOL project's file structure."""
    snapshot_id: str = Field(default_factory=lambda: f"snap_{uuid.uuid4().hex[:8]}", 
                          description="Unique identifier for this snapshot")
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat(), 
                         description="ISO 8601 timestamp of snapshot creation")
    root_path: str = Field(..., description="Absolute path to project root")
    files: List[FileEntry] = Field(default_factory=list, description="List of files in the project")

class ASTEnvelope(BaseModel):
    """Container for AST and related metadata."""
    ast: Dict[str, Any] = Field(..., description="The actual AST")
    source_path: str = Field(..., description="Path to the source file")
    parse_errors: List[Dict[str, Any]] = Field(default_factory=list, description="Any parsing errors")
    symbols: Dict[str, Any] = Field(default_factory=dict, description="Symbol table")

class TranslationTask(BaseModel):
    """A unit of work for the translation pipeline."""
    task_id: str = Field(default_factory=lambda: f"task_{uuid.uuid4().hex[:8]}", 
                       description="Unique identifier for this task")
    source_code: str = Field(..., description="The source code to translate")
    source_path: str = Field(..., description="Path to the source file")
    chunk_type: ChunkType = Field(..., description="Type of code chunk")
    status: TranslationStatus = Field(TranslationStatus.PENDING, description="Current status")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
    dependencies: List[str] = Field(default_factory=list, description="Task IDs this task depends on")
    created_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat(), 
                          description="ISO 8601 timestamp of task creation")
    updated_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat(),
                          description="ISO 8601 timestamp of last update")

    def update_status(self, status: TranslationStatus):
        """Update the task status and timestamp."""
        self.status = status
        self.updated_at = datetime.utcnow().isoformat()

class TranslationResult(BaseModel):
    """Result of a translation task."""
    task_id: str = Field(..., description="ID of the translated task")
    source_code: str = Field(..., description="Original source code")
    translated_code: str = Field(default="", description="Translated code")
    status: TranslationStatus = Field(TranslationStatus.PENDING, description="Final status")
    errors: List[str] = Field(default_factory=list, description="Any errors during translation")
    warnings: List[str] = Field(default_factory=list, description="Any warnings during translation")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
    execution_time: float = Field(0.0, description="Time taken to translate in seconds")
    confidence: float = Field(1.0, description="Confidence score of the translation (0.0 to 1.0)")
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat(),
                         description="ISO 8601 timestamp of translation completion")

class TestStatus(str, Enum):
    """Status of a test run."""
    NOT_RUN = "not_run"
    PASSED = "passed"
    FAILED = "failed"
    ERROR = "error"
    SKIPPED = "skipped"

class TestCase(BaseModel):
    """A single test case for the translated code."""
    test_id: str = Field(default_factory=lambda: f"tc_{uuid.uuid4().hex[:8]}",
                       description="Unique identifier for this test case")
    name: str = Field(..., description="Name of the test case")
    description: str = Field("", description="Description of what the test verifies")
    input_data: Dict[str, Any] = Field(default_factory=dict, description="Input data for the test")
    expected_output: Dict[str, Any] = Field(default_factory=dict, description="Expected output data")
    actual_output: Optional[Dict[str, Any]] = Field(None, description="Actual output from test execution")
    status: TestStatus = Field(TestStatus.NOT_RUN, description="Test case status")
    execution_time: Optional[float] = Field(None, description="Time taken to execute this test case")
    error_message: Optional[str] = Field(None, description="Error message if test failed")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional test case metadata")

class TestResult(BaseModel):
    """Result of running tests on translated code."""
    test_id: str = Field(default_factory=lambda: f"test_{uuid.uuid4().hex[:8]}",
                       description="Unique identifier for this test run")
    status: TestStatus = Field(TestStatus.NOT_RUN, description="Overall test status")
    test_cases: List[TestCase] = Field(default_factory=list, description="Individual test cases")
    passed: int = Field(0, description="Number of passed tests")
    failed: int = Field(0, description="Number of failed tests")
    errors: int = Field(0, description="Number of errors")
    skipped: int = Field(0, description="Number of skipped tests")
    execution_time: float = Field(0.0, description="Time taken to run tests in seconds")
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat(),
                         description="ISO 8601 timestamp of test completion")
    log: List[str] = Field(default_factory=list, description="Test execution log")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional test run metadata")


class TranslationReport(BaseModel):
    """Comprehensive report of the translation process."""
    report_id: str = Field(default_factory=lambda: f"report_{uuid.uuid4().hex[:8]}",
                         description="Unique identifier for this report")
    project_name: str = Field(..., description="Name of the translated project")
    start_time: str = Field(..., description="ISO 8601 timestamp when translation started")
    end_time: str = Field(..., description="ISO 8601 timestamp when translation completed")
    duration_seconds: float = Field(..., description="Total duration of translation in seconds")
    total_files: int = Field(0, description="Total number of files processed")
    files_processed: int = Field(0, description="Number of files successfully processed")
    files_failed: int = Field(0, description="Number of files that failed processing")
    total_chunks: int = Field(0, description="Total number of translation tasks")
    chunks_completed: int = Field(0, description="Number of successfully completed tasks")
    chunks_failed: int = Field(0, description="Number of failed tasks")
    test_results: Dict[str, TestResult] = Field(default_factory=dict, 
                                              description="Results of test executions")
    summary: str = Field("", description="Human-readable summary of the translation")
    warnings: List[str] = Field(default_factory=list, description="Non-critical issues found")
    errors: List[str] = Field(default_factory=list, description="Critical errors encountered")
    metrics: Dict[str, Any] = Field(default_factory=dict, 
                                  description="Performance and quality metrics")


class ProjectConfig(BaseModel):
    """Configuration for the COBOL to Java translation project."""
    name: str = Field(..., description="Name of the project")
    description: str = Field("", description="Project description")
    source_dirs: List[str] = Field(default_factory=list, 
                                 description="List of source directories to process")
    output_dir: str = Field("output", description="Output directory for translated code")
    include_patterns: List[str] = Field(
        default_factory=lambda: ["*.cbl", "*.cob", "*.cpy"],
        description="File patterns to include in processing"
    )
    exclude_patterns: List[str] = Field(
        default_factory=list,
        description="File patterns to exclude from processing"
    )
    copybook_paths: List[str] = Field(
        default_factory=list,
        description="Additional paths to search for copybooks"
    )
    jcl_paths: List[str] = Field(
        default_factory=list,
        description="Paths containing JCL files"
    )
    java_package: str = Field(
        "com.example.cobol",
        description="Base Java package for generated code"
    )
    java_version: str = Field(
        "11",
        description="Target Java version for generated code"
    )
    encoding: str = Field(
        "cp037",
        description="Character encoding for source files"
    )
    settings: Dict[str, Any] = Field(
        default_factory=dict,
        description="Additional settings for the translation process"
    )
    metadata: Dict[str, Any] = Field(
        default_factory=dict,
        description="Arbitrary metadata about the project"
    )
