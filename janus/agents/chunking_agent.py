"""
Chunking Agent for COBOL to Java Translation

This module is responsible for breaking down COBOL programs into smaller, more manageable chunks
that can be processed individually by the translation pipeline.
"""
from __future__ import annotations

import logging
from dataclasses import dataclass, field
from enum import Enum, auto
from pathlib import Path
from typing import Dict, List, Optional, Set, Union, Any

from ..orchestrator.contracts import TranslationTask, ChunkType

logger = logging.getLogger(__name__)

@dataclass
class CodeChunk:
    """Represents a chunk of COBOL code for translation."""
    chunk_id: str
    source_code: str
    chunk_type: ChunkType
    metadata: Dict[str, Any] = field(default_factory=dict)
    dependencies: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert the chunk to a dictionary."""
        return {
            'chunk_id': self.chunk_id,
            'source_code': self.source_code,
            'chunk_type': self.chunk_type.value,
            'metadata': self.metadata,
            'dependencies': self.dependencies
        }

class ChunkingAgent:
    """Agent responsible for breaking down COBOL programs into chunks."""
    
    def __init__(self, max_chunk_size: int = 200):
        """Initialize the chunking agent.
        
        Args:
            max_chunk_size: Maximum number of lines per chunk
        """
        self.max_chunk_size = max_chunk_size
    
    def chunk_program(self, source_code: str, file_path: str) -> List[CodeChunk]:
        """Break down a COBOL program into chunks.
        
        Args:
            source_code: The complete source code of the COBOL program
            file_path: Path to the source file (for identification)
            
        Returns:
            List of code chunks
        """
        if not source_code.strip():
            return []
            
        # Split the code into lines and remove empty lines
        lines = [line for line in source_code.splitlines() if line.strip()]
        
        # For now, use simple line-based chunking
        # In a real implementation, this would be more sophisticated
        chunks = []
        current_chunk = []
        chunk_id = 0
        
        for i, line in enumerate(lines):
            current_chunk.append(line)
            
            # Check if we've reached the maximum chunk size
            if len(current_chunk) >= self.max_chunk_size or i == len(lines) - 1:
                chunk_id += 1
                chunk = CodeChunk(
                    chunk_id=f"{Path(file_path).stem}_chunk_{chunk_id}",
                    source_code='\n'.join(current_chunk),
                    chunk_type=ChunkType.PROCEDURE,
                    metadata={
                        'start_line': i - len(current_chunk) + 1,
                        'end_line': i + 1,
                        'file_path': file_path
                    }
                )
                chunks.append(chunk)
                current_chunk = []
        
        return chunks
    
    def create_translation_tasks(self, chunks: List[CodeChunk]) -> List[TranslationTask]:
        """Convert chunks into translation tasks.
        
        Args:
            chunks: List of code chunks
            
        Returns:
            List of translation tasks
        """
        tasks = []
        
        for chunk in chunks:
            task = TranslationTask(
                task_id=chunk.chunk_id,
                source_code=chunk.source_code,
                source_path=chunk.metadata.get('file_path', ''),
                chunk_type=chunk.chunk_type,
                metadata=chunk.metadata,
                dependencies=chunk.dependencies
            )
            tasks.append(task)
        
        return tasks
