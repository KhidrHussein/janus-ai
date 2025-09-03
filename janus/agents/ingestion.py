from __future__ import annotations

import fnmatch
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional, TYPE_CHECKING

# Use string literals for type hints to avoid circular imports
if TYPE_CHECKING:
    from ..orchestrator.contracts import ProjectSnapshot, FileEntry, FileType

from ..utils.hashing import sha256_file

# Simple file type detection by extension; can be extended with content heuristics
PROGRAM_EXTS = {".cob", ".cbl", ".cobol"}
COPYBOOK_EXTS = {".cpy", ".copy"}
JCL_EXTS = {".jcl"}


@dataclass
class ProjectIngestionAgent:
    """Agent responsible for ingesting and classifying source files from a workspace."""
    
    includes: Optional[List[str]] = None
    excludes: Optional[List[str]] = None
    
    def __post_init__(self):
        self.includes = self.includes or ["*", "**/*"]
        self.excludes = self.excludes or []
    
    @staticmethod
    def _classify(path: Path) -> 'FileType':
        """Classify a file based on its extension."""
        ext = path.suffix.lower()
        if ext in PROGRAM_EXTS:
            return FileType.program
        if ext in COPYBOOK_EXTS:
            return FileType.copybook
        if ext in JCL_EXTS:
            return FileType.jcl
        return FileType.other
    
    @staticmethod
    def _match_any(patterns: List[str], relpath: str) -> bool:
        """Check if a path matches any of the given patterns."""
        return any(fnmatch.fnmatch(relpath, p) for p in patterns)
    
    def ingest_project(self, workspace: str) -> 'ProjectSnapshot':
        """
        Recursively scan a workspace for source files and create a project snapshot.
        
        Args:
            workspace: Path to the workspace root directory
            
        Returns:
            ProjectSnapshot containing all discovered files with metadata
        """
        from ..orchestrator.contracts import FileEntry, FileType, ProjectSnapshot
        
        workspace_path = Path(workspace).resolve()
        files: List[FileEntry] = []
        
        # Process includes and excludes
        for include in self.includes:
            for file_path in workspace_path.glob(include):
                if not file_path.is_file():
                    continue
                    
                rel_path = str(file_path.relative_to(workspace_path))
                if self._match_any(self.excludes, rel_path):
                    continue
                    
                file_type = self._classify(file_path)
                file_hash = sha256_file(file_path)
                
                files.append(FileEntry(
                    path=str(file_path.absolute()),
                    hash=file_hash,
                    type=file_type
                ))
        
        return ProjectSnapshot(
            workspace_root=workspace,
            files=files
        )


# For backward compatibility
def ingest_project(
    workspace: str | Path,
    includes: Optional[List[str]] = None,
    excludes: Optional[List[str]] = None,
) -> 'ProjectSnapshot':
    """Legacy function that creates a ProjectIngestionAgent and calls ingest_project on it."""
    agent = ProjectIngestionAgent(includes=includes, excludes=excludes)
    return agent.ingest_project(workspace)
