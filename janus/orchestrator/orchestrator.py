"""
Core orchestrator for managing the COBOL to Java translation workflow.
"""
from __future__ import annotations

import logging
import time
import os
import re
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Dict, List, Optional, Any, Set, Tuple

from .contracts import (
    ProjectSnapshot,
    FileEntry,
    ASTEnvelope,
    TranslationTask,
    TranslationResult,
    TranslationStatus,
    ChunkType,
    FileType,
    TestResult
)
from ..agents.ingestion import ProjectIngestionAgent
from ..agents.parser_cobol import COBOLParserAgent
from ..agents.dependency_graph import DependencyGraph
from ..agents.semantic_extractor import SemanticExtractor
from ..agents.chunking_agent import ChunkingAgent
from ..agents.hybrid_translator import HybridTranslator

logger = logging.getLogger(__name__)

class WorkflowState(str, Enum):
    """Possible states of the translation workflow."""
    INITIALIZED = "initialized"
    INGESTION = "ingestion"
    PARSING = "parsing"
    DEPENDENCY_ANALYSIS = "dependency_analysis"
    SEMANTIC_ANALYSIS = "semantic_analysis"
    CHUNKING = "chunking"
    TRANSLATION = "translation"
    POST_PROCESSING = "post_processing"
    TESTING = "testing"
    COMPLETED = "completed"
    FAILED = "failed"

class Orchestrator:
    """
    Main orchestrator that manages the translation workflow.
    """
    
    def __init__(self, workspace_root: str, output_dir: str):
        """
        Initialize the orchestrator with workspace and output directories.
        
        Args:
            workspace_root: Path to the root directory containing COBOL sources
            output_dir: Path where translated Java code will be written
        """
        self.workspace_root = Path(workspace_root).absolute()
        self.output_dir = Path(output_dir).absolute()
        self.state = WorkflowState.INITIALIZED
        self.start_time = time.time()
        
        # Data stores
        self.snapshot: Optional[ProjectSnapshot] = None
        self.ast_cache: Dict[str, ASTEnvelope] = {}
        self.semantic_models: Dict[str, Dict] = {}
        self.tasks: List[TranslationTask] = []
        self.results: Dict[str, TranslationResult] = {}
        self.test_results: Dict[str, TestResult] = {}
        
        # Initialize agents
        self.ingestion_agent = ProjectIngestionAgent()
        self.parser_agent = COBOLParserAgent()
        self.dependency_agent = DependencyGraph()
        self.semantic_agent = SemanticExtractor()
        self.chunking_agent = ChunkingAgent()
        self.translator = HybridTranslator()
        
        # Create output directories
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def run(self) -> bool:
        """Execute the complete translation workflow."""
        try:
            logger.info("Starting COBOL to Java translation workflow")
            self._ingest_sources()
            self._parse_sources()
            self._analyze_dependencies()
            self._extract_semantics()
            self._chunk_programs()
            self._translate_chunks()
            self._post_process()
            self._run_tests()
            
            self.state = WorkflowState.COMPLETED
            elapsed = time.time() - self.start_time
            logger.info(f"Translation completed successfully in {elapsed:.2f} seconds")
            return True
            
        except Exception as e:
            self.state = WorkflowState.FAILED
            elapsed = time.time() - self.start_time
            logger.error(f"Translation failed after {elapsed:.2f} seconds: {str(e)}", 
                        exc_info=True)
            return False
        
    def _ingest_sources(self) -> None:
        """Run the ingestion agent to discover all source files."""
        self.state = WorkflowState.INGESTION
        logger.info(f"Discovering COBOL sources in {self.workspace_root}")
        
        self.snapshot = self.ingestion_agent.ingest_project(str(self.workspace_root))
        logger.info(f"Discovered {len(self.snapshot.files)} files in project")
    
    def _parse_sources(self) -> None:
        """Parse all COBOL source files into ASTs."""
        self.state = WorkflowState.PARSING
        if not self.snapshot:
            raise RuntimeError("No project snapshot available. Run _ingest_sources() first.")
        
        logger.info("Parsing COBOL sources...")
        parsed_count = 0
        
        for file in self.snapshot.files:
            if file.type in [FileType.PROGRAM, FileType.COPYBOOK]:
                try:
                    file_path = Path(file.path)
                    if not file_path.is_absolute():
                        file_path = self.workspace_root / file_path
                    
                    logger.debug(f"Parsing {file_path}")
                    ast_envelope = self.parser_agent.parse_file(file_path)
                    
                    if ast_envelope and ast_envelope.ast:
                        # Store the AST with the relative path as the key for consistency
                        rel_path = str(Path(file.path))  # Use the original path from snapshot which is relative
                        self.ast_cache[rel_path] = ast_envelope
                        parsed_count += 1
                    else:
                        logger.warning(f"Empty AST for {file_path}")
                        
                except Exception as e:
                    logger.error(f"Failed to parse {file_path}: {str(e)}", exc_info=True)
        
        logger.info(f"Successfully parsed {parsed_count}/{len(self.ast_cache)} files")
    
    def _analyze_dependencies(self) -> None:
        """Analyze dependencies between program units."""
        self.state = WorkflowState.DEPENDENCY_ANALYSIS
        logger.info("Analyzing program dependencies...")
        
        # Build the dependency graph
        for file_path, ast_envelope in self.ast_cache.items():
            if ast_envelope.ast and 'programName' in ast_envelope.ast:
                program_name = ast_envelope.ast['programName']
                self.dependency_agent.add_node(program_name, file_path)
        
        # TODO: Analyze CALL and PERFORM statements to build edges
        logger.info(f"Dependency graph built with {len(self.dependency_agent.nodes)} nodes")
    
    def _extract_semantics(self) -> None:
        """Extract semantic information from the parsed sources."""
        self.state = WorkflowState.SEMANTIC_ANALYSIS
        logger.info("Extracting semantic information...")
        
        for file_path, ast_envelope in self.ast_cache.items():
            try:
                semantic_model = self.semantic_agent.extract(ast_envelope)
                if semantic_model and 'program' in semantic_model:
                    self.semantic_models[file_path] = semantic_model
                    logger.debug(f"Extracted semantics for {file_path}")
            except Exception as e:
                logger.error(f"Failed to extract semantics for {file_path}: {str(e)}", 
                            exc_info=True)
        
        logger.info(f"Extracted semantics for {len(self.semantic_models)} files")
    
    def _chunk_programs(self) -> None:
        """Break down programs into smaller chunks for translation."""
        self.state = WorkflowState.CHUNKING
        logger.info("Chunking programs...")
        
        for file_path, ast_envelope in self.ast_cache.items():
            if file_path not in self.semantic_models:
                continue
                
            try:
                # Create chunks for this program
                chunks = self.chunking_agent.chunk_program(
                    source_code=ast_envelope.source_code,
                    file_path=file_path
                )
                
                # Convert chunks to translation tasks
                tasks = self.chunking_agent.create_translation_tasks(chunks)
                self.tasks.extend(tasks)
                
                logger.debug(f"Created {len(tasks)} chunks for {file_path}")
                
            except Exception as e:
                logger.error(f"Failed to chunk {file_path}: {str(e)}", exc_info=True)
        
        logger.info(f"Created {len(self.tasks)} translation tasks")
    
    def _translate_chunks(self) -> None:
        """Translate all chunks using the hybrid translator."""
        self.state = WorkflowState.TRANSLATION
        logger.info(f"Starting translation of {len(self.tasks)} chunks...")
        
        for task in self.tasks:
            try:
                task.status = TranslationStatus.IN_PROGRESS
                
                # Translate using the hybrid translator
                result = self.translator.translate(task)
                
                # Ensure the source path is set on the result in metadata
                if not hasattr(result, 'metadata') or not result.metadata:
                    result.metadata = {}
                result.metadata['source_path'] = task.source_path
                
                # Store the result
                self.results[task.task_id] = result
                task.status = result.status
                
                logger.debug(f"Translated chunk {task.task_id} with status {result.status}")
                
            except Exception as e:
                logger.error(f"Failed to translate chunk {task.task_id}: {str(e)}", 
                            exc_info=True)
                task.status = TranslationStatus.FAILED
    
    def _post_process(self) -> None:
        """Post-process translated code and assemble final output."""
        self.state = WorkflowState.POST_PROCESSING
        logger.info("Post-processing translated code...")
        
        # Group results by source file
        file_groups: Dict[str, List[TranslationResult]] = {}
        
        for task in self.tasks:
            if task.task_id in self.results:
                result = self.results[task.task_id]
                source_path = result.metadata.get('source_path') if hasattr(result, 'metadata') and result.metadata else None
                if not source_path:
                    logger.warning(f"No source_path found in metadata for task {task.task_id}")
                    continue
                    
                if source_path not in file_groups:
                    file_groups[source_path] = []
                file_groups[source_path].append(result)
        
        # Assemble final Java files
        for file_path, results in file_groups.items():
            try:
                self._assemble_java_file(file_path, results)
            except Exception as e:
                logger.error(f"Failed to assemble Java file for {file_path}: {str(e)}", 
                            exc_info=True)
    
    def _assemble_java_file(self, source_path: str, results: List[TranslationResult]) -> None:
        """Assemble translated chunks into a complete Java file."""
        # Get the program name from the semantic model
        program_name = "UnknownProgram"
        if source_path in self.semantic_models:
            program_name = self.semantic_models[source_path].get('program', program_name)
        
        # Create Java package structure
        rel_path = Path(source_path).relative_to(self.workspace_root)
        java_package = '.'.join(rel_path.parts[:-1])  # Use directory structure as package
        java_package = java_package.replace('-', '_').lower()
        
        # Create output directory
        output_dir = self.output_dir / rel_path.parent
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Start building Java file content
        java_lines = [
            f"package {java_package};",
            "",
            "import java.math.BigDecimal;",
            "import java.util.*;",
            "",
            f"public class {program_name} {{"
        ]
        
        # Add translated code from each chunk
        for result in results:
            if result.status == TranslationStatus.COMPLETED and result.translated_code:
                java_lines.append("    // Translated chunk")
                for line in result.translated_code.splitlines():
                    java_lines.append(f"    {line}" if line.strip() else "")
        
        # Close the class
        java_lines.extend(["}", ""])  # Extra newline at end
        
        # Write to file
        output_file = output_dir / f"{program_name}.java"
        output_file.write_text('\n'.join(java_lines))
        logger.info(f"Generated Java file: {output_file}")
    
    def _run_tests(self) -> None:
        """Run tests on the translated code."""
        self.state = WorkflowState.TESTING
        logger.info("Running tests on translated code...")
        
        # TODO: Implement actual test execution
        test_result = TestResult(
            test_id="test_1",
            status="not_run",  # Should be an enum value
            test_cases=[],
            passed=0,
            failed=0,
            errors=0,
            skipped=0,
            execution_time=0.0,
            timestamp=datetime.utcnow().isoformat(),
            log=["Test execution not implemented yet"]
        )
        
        self.test_results["default_test"] = test_result
        logger.info("Test execution completed")
        
        # TODO: Implement dependency analysis using the dependency agent
        # This will populate call graphs and data access patterns
        
    def _extract_semantics(self) -> None:
        """Extract semantic information from the parsed sources."""
        self.state = WorkflowState.SEMANTIC_ANALYSIS
        logger.info("Extracting semantic information...")
        
        # TODO: Implement semantic extraction to identify data structures and types
        
    def _chunk_programs(self) -> None:
        """Break down programs into smaller translation tasks."""
        self.state = WorkflowState.CHUNKING
        logger.info("Chunking programs into translation tasks...")
        
        if not self.snapshot:
            logger.warning("No project snapshot available for chunking")
            return
            
        # Clear any existing tasks
        self.tasks = []
        
        # Process each file in the snapshot
        for file in self.snapshot.files:
            if file.type not in [FileType.PROGRAM, FileType.COPYBOOK]:
                continue
                
            # Get the AST for this file
            ast_envelope = self.ast_cache.get(file.path)
            if not ast_envelope:
                logger.warning(f"No AST found for file: {file.path}")
                continue
                
            # Create chunks for this file
            try:
                chunks = self.chunking_agent.chunk_program(ast_envelope)
                
                # Create translation tasks for each chunk
                tasks = self.chunking_agent.create_translation_tasks(chunks)
                self.tasks.extend(tasks)
                
                logger.info(f"Created {len(tasks)} translation tasks for {file.path}")
                
            except Exception as e:
                logger.error(f"Error chunking program {file.path}: {str(e)}", exc_info=True)
        
    def _translate_chunks(self) -> None:
        """Translate all chunks using the translation pipeline."""
        from ..agents.translator_rule import generate_java
        
        self.state = WorkflowState.TRANSLATION
        logger.info(f"Starting translation of {len(self.tasks)} chunks...")
        
        # Process each translation task
        for task in self.tasks:
            try:
                # Generate Java code using the rule-based translator
                result = generate_java(task)
                
                # Ensure source_path is set in metadata for post-processing
                if not hasattr(result, 'metadata') or not result.metadata:
                    result.metadata = {}
                result.metadata['source_path'] = task.source_path
                
                # Store the result
                self.results[task.task_id] = result
                
                # Log the result
                if result.status == TranslationStatus.COMPLETED:
                    logger.info(f"Successfully translated task {task.task_id}")
                else:
                    logger.error(f"Failed to translate task {task.task_id}: {', '.join(result.errors)}")
                    
            except Exception as e:
                logger.error(f"Error translating task {task.task_id}: {str(e)}")
                self.results[task.task_id] = TranslationResult(
                    task_id=task.task_id,
                    source_code=task.source_code,
                    translated_code="",
                    status=TranslationStatus.FAILED,
                    errors=[f"Translation error: {str(e)}"],
                    warnings=[],
                    execution_time=0.0,
                    timestamp=datetime.utcnow().isoformat(),
                    metadata={'source_path': task.source_path}
                )
        
        # Check if all translations were successful
        all_successful = all(
            result.status == TranslationStatus.COMPLETED 
            for result in self.results.values()
        )
        
        if all_successful:
            logger.info(f"Successfully translated all {len(self.tasks)} chunks")
        else:
            failed = sum(1 for r in self.results.values() 
                        if r.status != TranslationStatus.COMPLETED)
            logger.warning(f"Translation completed with {failed} failed chunks out of {len(self.tasks)}")
        
    def _post_process(self) -> None:
        """Post-process translated code and assemble the final output."""
        self.state = WorkflowState.POST_PROCESSING
        logger.info("Post-processing translated code...")
        logger.debug(f"Total results to process: {len(self.results) if self.results else 0}")
        
        if not self.results:
            logger.warning("No translation results to process")
            return
            
        # Log all result IDs and statuses for debugging
        for i, (result_id, result) in enumerate(self.results.items(), 1):
            logger.debug(f"Result {i}: id={result_id}, status={getattr(result, 'status', 'N/A')}, "
                        f"source_path={getattr(result, 'source_path', 'N/A')}")
        
        # Group results by source file
        results_by_file = {}
        for result_id, result in self.results.items():
            # First try to get source_path from metadata, then fall back to direct attribute
            source_path = result.metadata.get('source_path') if hasattr(result, 'metadata') and result.metadata else getattr(result, 'source_path', None)
            if not source_path:
                logger.warning(f"Result {result_id} has no source_path, skipping")
                continue
                
            if source_path not in results_by_file:
                results_by_file[source_path] = []
            results_by_file[source_path].append(result)
            logger.debug(f"Added result {result_id} for {source_path}")
        
        logger.info(f"Found {len(results_by_file)} source files with translation results")
        
        # Save each translated file
        for source_path, results in results_by_file.items():
            try:
                logger.info(f"Processing file: {source_path} with {len(results)} result(s)")
                self._assemble_java_file(source_path, results)
            except Exception as e:
                logger.error(f"Error post-processing {source_path}: {str(e)}", exc_info=True)
    
    def _assemble_java_file(self, source_path: str, results: List[TranslationResult]) -> None:
        """Assemble translated chunks into a complete Java file."""
        logger.debug(f"_assemble_java_file called with source_path={source_path}, {len(results)} results")
        
        if not results:
            logger.warning("No results provided to _assemble_java_file")
            return
            
        # Get the program name from the first result's source code or use the filename
        program_name = None
        for result in results:
            if hasattr(result, 'source_code') and result.source_code:
                # Try to extract program name from source code
                import re
                match = re.search(r'PROGRAM-ID\.\s*(\w+)', result.source_code, re.IGNORECASE)
                if match:
                    program_name = match.group(1).upper()
                    logger.debug(f"Extracted program name from source: {program_name}")
                    break
        
        # Fall back to filename if program name not found
        if not program_name:
            program_name = Path(source_path).stem.upper()
            logger.debug(f"Using filename as program name: {program_name}")
        
        # Ensure output directory exists
        os.makedirs(self.output_dir, exist_ok=True)
        
        # Corrected file path construction
        output_file = self.output_dir / f"{program_name}.java"
        logger.debug(f"Output file will be: {output_file}")
        
        # Combine all translated chunks
        java_code = []
        for i, result in enumerate(results):
            if hasattr(result, 'translated_code') and result.translated_code:
                java_code.append(result.translated_code)
                logger.debug(f"Added translated code from result {i+1}, length: {len(result.translated_code)}")
            else:
                logger.warning(f"Result {i+1} missing translated_code")
                
        if not java_code:
            logger.warning(f"No translated code found for {source_path}")
            return
            
        # Write to file
        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write("\n".join(java_code))
            logger.info(f"Successfully wrote {len(''.join(java_code))} characters to {output_file}")
            logger.debug(f"File exists after writing: {os.path.exists(output_file)}")
        except Exception as e:
            logger.error(f"Error writing to {output_file}: {str(e)}", exc_info=True)
        
    def _run_tests(self) -> None:
        """Run tests on the translated code."""
        self.state = WorkflowState.TESTING
        logger.info("Running tests on translated code...")
        
        # TODO: Implement test execution and verification
    
    def get_progress(self) -> Dict[str, Any]:
        """
        Get the current progress of the translation.
        
        Returns:
            Dict containing progress information
        """
        return {
            "state": self.state.value,
            "files_processed": len(self.ast_cache),
            "tasks_completed": sum(1 for r in self.results.values() if r.status == "success"),
            "total_tasks": len(self.tasks),
        }


def create_orchestrator(workspace_root: str, output_dir: str) -> Orchestrator:
    """
    Factory function to create and configure an Orchestrator instance.
    
    Args:
        workspace_root: Path to the workspace root directory
        output_dir: Path to the output directory for translated code
        
    Returns:
        Configured Orchestrator instance
    """
    return Orchestrator(workspace_root, output_dir)