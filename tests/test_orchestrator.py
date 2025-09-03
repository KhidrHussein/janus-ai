"""Tests for the Janus Orchestrator."""
import pytest
import tempfile
import shutil
from pathlib import Path
from unittest.mock import MagicMock, patch

from janus.orchestrator import (
    Orchestrator,
    WorkflowState,
    create_orchestrator,
    ProjectSnapshot,
    FileEntry,
    FileType,
)


@pytest.fixture
def sample_workspace():
    """Create a temporary workspace with sample COBOL files."""
    temp_dir = tempfile.mkdtemp(prefix="janus_test_")
    cobol_dir = Path(temp_dir) / "cobol_src"
    cobol_dir.mkdir()
    
    # Create a simple COBOL program
    (cobol_dir / "HELLO.cbl").write_text(
        """       IDENTIFICATION DIVISION.
       PROGRAM-ID. HELLO.
       PROCEDURE DIVISION.
           DISPLAY "Hello, World!".
           STOP RUN.
"""
    )
    
    # Create a sample copybook
    (cobol_dir / "COPYBOOK.cpy").write_text(
        """       01  CUSTOMER-RECORD.
            05  CUSTOMER-ID     PIC 9(5).
            05  CUSTOMER-NAME   PIC X(20).
            05  FILLER          PIC X(55).
"""
    )
    
    yield temp_dir, cobol_dir
    
    # Cleanup
    shutil.rmtree(temp_dir, ignore_errors=True)


def test_orchestrator_initialization():
    """Test that the orchestrator initializes correctly."""
    with tempfile.TemporaryDirectory() as temp_dir:
        orchestrator = create_orchestrator(
            workspace_root=temp_dir,
            output_dir=Path(temp_dir) / "output"
        )
        
        assert isinstance(orchestrator, Orchestrator)
        assert orchestrator.state == WorkflowState.INITIALIZED
        assert orchestrator.workspace_root == Path(temp_dir).absolute()
        assert (Path(temp_dir) / "output").exists()


@patch('janus.agents.ingestion.ProjectIngestionAgent.ingest_project')
def test_orchestrator_ingestion(mock_ingest, sample_workspace):
    """Test the ingestion phase of the orchestrator."""
    temp_dir, cobol_dir = sample_workspace
    output_dir = Path(temp_dir) / "output"
    
    # Setup mock
    mock_snapshot = ProjectSnapshot(
        workspace_root=str(cobol_dir),
        files=[
            FileEntry(
                path=str(cobol_dir / "HELLO.cbl"),
                hash="abc123",
                type=FileType.program
            ),
            FileEntry(
                path=str(cobol_dir / "COPYBOOK.cpy"),
                hash="def456",
                type=FileType.copybook
            )
        ]
    )
    mock_ingest.return_value = mock_snapshot
    
    # Run test
    orchestrator = create_orchestrator(
        workspace_root=str(cobol_dir),
        output_dir=output_dir
    )
    
    # Test ingestion
    orchestrator._ingest_sources()
    
    assert orchestrator.state == WorkflowState.INGESTION
    assert orchestrator.snapshot == mock_snapshot
    mock_ingest.assert_called_once()


@patch('janus.agents.parser_cobol.COBOLParserAgent.parse_file')
def test_orchestrator_parsing(mock_parse, sample_workspace):
    """Test the parsing phase of the orchestrator."""
    temp_dir, cobol_dir = sample_workspace
    output_dir = Path(temp_dir) / "output"
    
    # Setup mock for parser
    mock_ast = {"type": "program", "name": "HELLO", "children": []}
    mock_parse.return_value = mock_ast
    
    # Create orchestrator with pre-ingested snapshot
    orchestrator = create_orchestrator(
        workspace_root=str(cobol_dir),
        output_dir=output_dir
    )
    
    # Setup pre-ingested state
    orchestrator.snapshot = ProjectSnapshot(
        workspace_root=str(cobol_dir),
        files=[
            FileEntry(
                path=str(cobol_dir / "HELLO.cbl"),
                hash="abc123",
                type=FileType.program
            )
        ]
    )
    
    # Test parsing
    orchestrator._parse_sources()
    
    assert orchestrator.state == WorkflowState.PARSING
    assert len(orchestrator.ast_cache) == 1
    assert str(cobol_dir / "HELLO.cbl") in orchestrator.ast_cache
    mock_parse.assert_called_once()


def test_workflow_state_enum():
    """Test that the WorkflowState enum is properly defined."""
    states = list(WorkflowState)
    expected_states = [
        'INITIALIZED', 'INGESTION', 'PARSING', 'DEPENDENCY_ANALYSIS',
        'SEMANTIC_ANALYSIS', 'CHUNKING', 'TRANSLATION', 'POST_PROCESSING',
        'TESTING', 'COMPLETED', 'FAILED'
    ]
    
    assert len(states) == len(expected_states)
    assert all(state.value.upper() == state.name for state in states)
    assert all(state.name in expected_states for state in states)
