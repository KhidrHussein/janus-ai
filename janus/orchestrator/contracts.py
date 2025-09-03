from __future__ import annotations

from enum import Enum
from pathlib import Path
from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field
import uuid


class FileType(str, Enum):
    program = "program"
    copybook = "copybook"
    jcl = "jcl"
    other = "other"


class FileEntry(BaseModel):
    path: str
    hash: str
    type: FileType
    encoding: str = "utf-8"


class ProjectSnapshot(BaseModel):
    snapshot_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    workspace_root: str
    files: List[FileEntry] = Field(default_factory=list)


class ASTEnvelope(BaseModel):
    path: str
    ast: Dict[str, Any]
    symbols: Dict[str, Any] = Field(default_factory=dict)


class TranslationTask(BaseModel):
    chunk_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    source_path: str
    source_code: str
    context: Dict[str, Any] = Field(default_factory=dict)


class TranslationStatus(str, Enum):
    success = "success"
    retry = "retry"
    fail = "fail"


class TranslationResult(BaseModel):
    status: TranslationStatus
    java_code: str = ""
    confidence_score: float = 0.0
    tokens_used: int = 0
    log: List[str] = Field(default_factory=list)


class TestReport(BaseModel):
    compiled: bool
    compile_errors: List[str] = Field(default_factory=list)
    unit_results: Dict[str, bool] = Field(default_factory=dict)
    diff_report: Optional[Dict[str, Any]] = None
