"""
End-to-end test for the COBOL to Java translation workflow.
"""
import os
import shutil
import tempfile
import unittest
from unittest.mock import patch, MagicMock
from datetime import datetime

from janus.orchestrator.orchestrator import Orchestrator
from janus.orchestrator.contracts import (
    FileType,
    FileEntry,
    ProjectSnapshot,
    TranslationStatus,
    TranslationTask,
    TranslationResult,
    ASTEnvelope,
)

SAMPLE_COBOL = """
       IDENTIFICATION DIVISION.
       PROGRAM-ID. HELLOWORLD.
       AUTHOR. TEST.
       
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 WS-NAME PIC X(20) VALUE 'WORLD'.
       
       PROCEDURE DIVISION.
           DISPLAY "HELLO " WS-NAME.
           STOP RUN.
"""

class TestEndToEndTranslation(unittest.TestCase):
    """End-to-end test for the translation workflow."""
    
    def setUp(self):
        """Set up test environment."""
        # Create a temporary directory for the test
        self.test_dir = tempfile.mkdtemp(prefix="janus_test_")
        
        # Create a sample COBOL file
        self.cobol_file = os.path.join(self.test_dir, "HELLOWORLD.cbl")
        with open(self.cobol_file, 'w', encoding='cp037') as f:
            f.write(SAMPLE_COBOL)
        
        # Set up output directory
        self.output_dir = os.path.join(self.test_dir, "output")
        os.makedirs(self.output_dir, exist_ok=True)
        
    def tearDown(self):
        """Clean up after tests."""
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)
    
    @patch('janus.agents.ingestion.ProjectIngestionAgent.ingest_project')
    @patch('janus.agents.parser_cobol.COBOLParserAgent.parse_file')
    @patch('janus.agents.semantic_extractor.SemanticExtractor.extract')
    @patch('janus.agents.chunking_agent.ChunkingAgent.chunk_program')
    @patch('janus.agents.chunking_agent.ChunkingAgent.create_translation_tasks')
    @patch('janus.agents.hybrid_translator.HybridTranslator.translate')
    def test_end_to_end_flow(self, mock_translate, mock_create_tasks, mock_chunk, 
                           mock_extract, mock_parse, mock_ingest):
        """Test the complete translation workflow."""
        # Mock the ingestion
        mock_ingest.return_value = ProjectSnapshot(
            root_path=self.test_dir,
            files=[
                FileEntry(
                    path=os.path.basename(self.cobol_file),
                    type=FileType.PROGRAM,
                    hash="testhash"
                )
            ]
        )
        
        # Mock the parsing - return an ASTEnvelope
        mock_parse.return_value = ASTEnvelope(
            source_path=self.cobol_file,
            source_code=SAMPLE_COBOL,
            ast={
                'programName': 'HELLOWORLD',
                'dataDivision': {},
                'procedureDivision': {}
            },
            parse_errors=[],
            symbols={},
            dependencies=[]
        )
        
        # Mock semantic extraction
        mock_extract.return_value = {
            'program': 'HELLOWORLD',
            'data_items': [
                {'name': 'WS-NAME', 'type': 'PIC X(20)', 'value': 'WORLD'}
            ]
        }
        
        # Mock chunking - return list of chunk dictionaries
        chunks = [
            {
                'chunk_id': 'chunk1',
                'source_code': 'DATA DIVISION...',
                'chunk_type': 'data_division',
                'start_line': 1,
                'end_line': 10,
                'source_path': self.cobol_file
            },
            {
                'chunk_id': 'chunk2',
                'source_code': 'PROCEDURE DIVISION...',
                'chunk_type': 'procedure_division',
                'start_line': 11,
                'end_line': 20,
                'source_path': self.cobol_file
            }
        ]
        mock_chunk.return_value = chunks
        
        # Mock creation of translation tasks
        mock_tasks = []
        for i, chunk in enumerate(chunks, 1):
            task = TranslationTask(
                task_id=f'task{i}',
                source_code=chunk['source_code'],
                source_path=chunk['source_path'],
                chunk_type=chunk['chunk_type'],
                start_line=chunk['start_line'],
                end_line=chunk['end_line'],
                status=TranslationStatus.PENDING,
                created_at=datetime.utcnow().isoformat(),
                updated_at=datetime.utcnow().isoformat()
            )
            mock_tasks.append(task)
        
        mock_create_tasks.return_value = mock_tasks

        # Define an async function to serve as the side effect
        async def async_translate_side_effect(task):
            return TranslationResult(
                task_id=task.task_id,
                source_code=task.source_code,
                translated_code=f'// Translated {task.chunk_type} to Java\n' \
                              f'package generated;\n' \
                              f'public class HELLOWORLD {{\n' \
                              f'    // Translated code here\n}}',
                status=TranslationStatus.COMPLETED,
                errors=[],
                warnings=[],
                execution_time=0.5,
                timestamp=datetime.utcnow().isoformat(),
                metadata={'source_path': task.source_path}
            )

        mock_translate.side_effect = async_translate_side_effect
        
        # Create and run the orchestrator
        orchestrator = Orchestrator(
            workspace_root=self.test_dir,
            output_dir=self.output_dir
        )
        
        success = orchestrator.run()
        
        # Verify the results
        self.assertTrue(success)
        self.assertEqual(orchestrator.state, 'completed')
        
        # Verify output file was created
        output_file = os.path.join(self.output_dir, "HELLOWORLD.java")
        self.assertTrue(os.path.exists(output_file))
        
        # Verify the output content
        with open(output_file, 'r') as f:
            content = f.read()
            self.assertIn('public class HELLOWORLD', content)
            self.assertIn('public static void main', content)