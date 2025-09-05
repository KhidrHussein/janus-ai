"""
Dependency Graph Builder for COBOL to Java Translation

This module is responsible for analyzing COBOL programs and building:
1. Call graphs (which programs call which other programs)
2. Data dependency graphs
3. Copybook inclusion graphs
"""
from __future__ import annotations

import logging
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Set, Optional, TYPE_CHECKING, Any

# Use string literals for type hints to avoid circular imports
if TYPE_CHECKING:
    from ..orchestrator.contracts import ASTEnvelope, FileType

logger = logging.getLogger(__name__)

@dataclass
class ProgramNode:
    """Represents a COBOL program in the dependency graph."""
    name: str
    path: str
    file_type: 'FileType'
    calls: Set[str] = field(default_factory=set)  # Programs called by this program
    called_by: Set[str] = field(default_factory=set)  # Programs that call this program
    uses_copybooks: Set[str] = field(default_factory=set)  # Copybooks used by this program
    data_dependencies: Set[str] = field(default_factory=set)  # Data items this program modifies

class DependencyGraph:
    """
    Represents the complete dependency graph of a COBOL codebase.
    """
    
    def __init__(self):
        self.programs: Dict[str, ProgramNode] = {}
        self.copybooks: Dict[str, List[str]] = defaultdict(list)  # copybook -> [programs that use it]
        self._nodes: Dict[str, Any] = {}  # For backward compatibility
        
    @property
    def nodes(self) -> Dict[str, Any]:
        """Get all nodes in the graph."""
        return {**self._nodes, **{k: v for k, v in self.programs.items()}}
        
    def add_node(self, program_name: str, file_path: str):
        """Add a program node to the dependency graph."""
        if program_name not in self.programs:
            from ..orchestrator.contracts import FileType  # Avoid circular import
            self.programs[program_name] = ProgramNode(
                name=program_name,
                path=file_path,
                file_type=FileType.PROGRAM
            )
            self._nodes[program_name] = self.programs[program_name]
            
    def add_program(self, ast_envelope: 'ASTEnvelope', file_type: 'FileType'):
        """Add a program to the dependency graph."""
        program_name = self._extract_program_name(ast_envelope.source_path, ast_envelope.ast)
        
        if program_name not in self.programs:
            self.programs[program_name] = ProgramNode(
                name=program_name,
                path=str(ast_envelope.source_path),
                file_type=file_type
            )
            self._nodes[program_name] = self.programs[program_name]
            
        # Update the program's dependencies
        self._analyze_dependencies(self.programs[program_name], ast_envelope.ast)
        
    def _extract_program_name(self, path: str, ast: dict) -> str:
        """Extract the program name from the AST or path."""
        # Try to get from AST first
        if 'program_name' in ast:
            return ast['program_name']
            
        # Fallback to filename without extension
        return Path(path).stem.upper()
        
    def _analyze_dependencies(self, node: 'ProgramNode', ast: Dict[str, Any]) -> None:
        """Analyze the AST to find program calls and copybook usages."""
        if not isinstance(ast, dict):
            return
            
        # Look for CALL statements
        if 'calls' in ast:
            for call in ast['calls']:
                node.calls.add(call.upper())
                
        # Look for COPY statements
        if 'copy_statements' in ast:
            for copy_stmt in ast['copy_statements']:
                copybook = copy_stmt.upper()
                node.uses_copybooks.add(copybook)
                self.copybooks[copybook].append(node.name)
                
        # Look for data dependencies in PROCEDURE DIVISION
        if 'procedure_division' in ast:
            self._analyze_data_dependencies(node, ast['procedure_division'])
            
    def _analyze_data_dependencies(self, node: 'ProgramNode', procedure_ast: Dict[str, Any]) -> None:
        """Analyze data dependencies in the PROCEDURE DIVISION."""
        # This is a simplified version - would need to be expanded based on actual AST structure
        if not isinstance(procedure_ast, dict):
            return
            
        # Look for MOVE, COMPUTE, and other statements that modify data
        for stmt_type in ['move_statements', 'compute_statements', 'set_statements']:
            if stmt_type in procedure_ast:
                for stmt in procedure_ast[stmt_type]:
                    if 'target' in stmt:
                        node.data_dependencies.add(stmt['target'].upper())
                        
    def get_callers(self, program_name: str) -> List[str]:
        """Get all programs that call the specified program."""
        program_name = program_name.upper()
        if program_name not in self.programs:
            return []
        return list(self.programs[program_name].called_by)
        
    def get_callees(self, program_name: str) -> List[str]:
        """Get all programs called by the specified program."""
        program_name = program_name.upper()
        if program_name not in self.programs:
            return []
        return list(self.programs[program_name].calls)
        
    def get_copybook_users(self, copybook_name: str) -> List[str]:
        """Get all programs that use the specified copybook."""
        return self.copybooks.get(copybook_name.upper(), [])
        
    def find_circular_dependencies(self) -> List[List[str]]:
        """
        Find circular dependencies between programs.
        
        Returns:
            List of cycles, where each cycle is a list of program names.
        """
        visited = set()
        rec_stack = set()
        cycles = []
        
        def visit(program_name):
            if program_name in rec_stack:
                # Found a cycle
                cycle_start = list(rec_stack).index(program_name)
                cycle = list(rec_stack)[cycle_start:]
                cycle.append(program_name)  # Close the cycle
                cycles.append(cycle)
                return
                
            if program_name in visited:
                return
                
            visited.add(program_name)
            rec_stack.add(program_name)
            
            for callee in self.get_callees(program_name):
                if callee in self.programs:  # Only visit programs in our graph
                    visit(callee)
                    
            rec_stack.remove(program_name)
        
        # Start DFS from each unvisited program
        for program_name in self.programs:
            if program_name not in visited:
                visit(program_name)
                
        return cycles

    def to_dict(self) -> dict:
        """Convert the dependency graph to a dictionary for serialization."""
        return {
            'programs': {
                name: {
                    'path': node.path,
                    'file_type': node.file_type.value,
                    'calls': list(node.calls),
                    'called_by': list(node.called_by),
                    'uses_copybooks': list(node.uses_copybooks),
                    'data_dependencies': list(node.data_dependencies)
                }
                for name, node in self.programs.items()
            },
            'copybooks': {
                name: users for name, users in self.copybooks.items()
            }
        }
        
    @classmethod
    def from_dict(cls, data: dict) -> 'DependencyGraph':
        """Create a DependencyGraph from a dictionary."""
        graph = cls()
        
        # Reconstruct programs
        for name, node_data in data.get('programs', {}).items():
            node = ProgramNode(
                name=name,
                path=node_data['path'],
                file_type=FileType(node_data['file_type']),
                calls=set(node_data.get('calls', [])),
                called_by=set(node_data.get('called_by', [])),
                uses_copybooks=set(node_data.get('uses_copybooks', [])),
                data_dependencies=set(node_data.get('data_dependencies', []))
            )
            graph.programs[name] = node
            
        # Reconstruct copybooks
        graph.copybooks = defaultdict(list, {
            name: users for name, users in data.get('copybooks', {}).items()
        })
        
        return graph
