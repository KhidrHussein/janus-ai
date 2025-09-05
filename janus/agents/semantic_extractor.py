"""
Semantic Extractor for COBOL to Java Translation

This module is responsible for extracting semantic information from COBOL programs,
including data structures, type information, and usage patterns.
"""
from __future__ import annotations

import logging
from dataclasses import dataclass, field
from enum import Enum, auto
from pathlib import Path
from typing import Dict, List, Optional, Set, Union, Any

from typing import TYPE_CHECKING, Any, Dict, List, Optional, Set, Union

# Use string literals for type hints to avoid circular imports
if TYPE_CHECKING:
    from ..orchestrator.contracts import ASTEnvelope, FileType

logger = logging.getLogger(__name__)


class CobolDataType(Enum):
    """Represents COBOL data types."""
    ALPHANUMERIC = auto()      # PIC X(n)
    NUMERIC = auto()           # PIC 9(n)
    SIGNED_NUMERIC = auto()    # PIC S9(n)
    PACKED_DECIMAL = auto()    # PIC S9(n) COMP-3
    BINARY = auto()            # PIC 9(n) COMP
    FLOATING_POINT = auto()    # COMP-1, COMP-2
    GROUP = auto()             # 01-49 level without PIC
    OCCURS = auto()            # OCCURS clause
    REDEFINES = auto()         # REDEFINES clause
    FILLER = auto()            # FILLER items


@dataclass
class DataItem:
    """Represents a COBOL data item with its properties."""
    name: str
    level: int
    data_type: CobolDataType
    pic_clause: Optional[str] = None
    occurs: Optional[Union[str, int]] = None
    redefines: Optional[str] = None
    value: Optional[str] = None
    usage: Optional[str] = None
    children: List[DataItem] = field(default_factory=list)
    parent: Optional[DataItem] = None
    start_pos: Optional[tuple[int, int]] = None
    end_pos: Optional[tuple[int, int]] = None

    @property
    def full_path(self) -> str:
        """Get the full hierarchical path of the data item."""
        if self.parent:
            return f"{self.parent.full_path}.{self.name}"
        return self.name

    def to_dict(self) -> dict:
        """Convert the data item to a dictionary for serialization."""
        return {
            'name': self.name,
            'level': self.level,
            'data_type': self.data_type.name,
            'pic_clause': self.pic_clause,
            'occurs': self.occurs,
            'redefines': self.redefines,
            'value': self.value,
            'usage': self.usage,
            'children': [child.to_dict() for child in self.children],
            'start_pos': self.start_pos,
            'end_pos': self.end_pos
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'DataItem':
        """Create a DataItem from a dictionary."""
        item = cls(
            name=data['name'],
            level=data['level'],
            data_type=CobolDataType[data['data_type']],
            pic_clause=data.get('pic_clause'),
            occurs=data.get('occurs'),
            redefines=data.get('redefines'),
            value=data.get('value'),
            usage=data.get('usage'),
            start_pos=tuple(data['start_pos']) if data.get('start_pos') else None,
            end_pos=tuple(data['end_pos']) if data.get('end_pos') else None
        )

        # Reconstruct children
        for child_data in data.get('children', []):
            child = cls.from_dict(child_data)
            child.parent = item
            item.children.append(child)

        return item


class SemanticExtractor:
    """Extracts semantic information from COBOL programs."""

    def __init__(self):
        self.data_models: Dict[str, Any] = {}
        self.current_program: Optional[str] = None
        self.current_section: Optional[str] = None
        self.current_record: Optional[DataItem] = None
        self.symbol_table: Dict[str, DataItem] = {}
        self._current_parent: Optional[DataItem] = None

    def extract(self, ast_envelope: 'ASTEnvelope') -> Dict[str, Any]:
        """Extract semantic information from a COBOL program's AST."""
        self._reset()
        self._process_ast(ast_envelope.ast)
        return self._to_dict()

    def _reset(self) -> None:
        """Reset the extractor's state."""
        self.data_models = {}
        self.current_program = None
        self.current_section = None
        self.current_record = None
        self.symbol_table = {}
        self._current_parent = None
        
    def _process_ast(self, node: Dict[str, Any]) -> None:
        """Process AST nodes recursively."""
        if not node:
            return

        node_type = node.get('type')

        # Process different node types
        if node_type == 'compilationUnit':
            self._process_compilation_unit(node)
        elif node_type == 'programIdParagraph':
            self.current_program = node.get('programName', {}).get('text', '').lower()
        elif node_type == 'dataDivision':
            self._process_data_division(node)
        elif node_type == 'dataDescriptionEntry':
            self._process_data_description(node)

    def _process_compilation_unit(self, node: Dict[str, Any]) -> None:
        """Process the compilation unit (root node)."""
        for child in node.get('children', []):
            self._process_ast(child)

    def _process_data_division(self, node: Dict[str, Any]) -> None:
        """Process the DATA DIVISION."""
        for child in node.get('children', []):
            if child.get('type') in ['fileSection', 'workingStorageSection', 'linkageSection']:
                self.current_section = child['type']
                self._process_ast(child)
                self.current_section = None

    def _process_data_description(self, node: Dict[str, Any]) -> None:
        """Process a data description entry."""
        level = int(node.get('levelNumber', '01').strip())
        name_node = node.get('dataName')
        if not name_node:
            return
            data_item = self._process_data_item(item)
            if data_item and data_item.level == 1:
                self.data_division[data_item.name] = data_item

    def _process_linkage_section(self, section: dict) -> None:
        """Process the LINKAGE SECTION."""
        for item in section.get('items', []):
            data_item = self._process_data_item(item, is_linkage=True)
            if data_item and data_item.level == 1:
                self.data_division[data_item.name] = data_item

    def _process_record(self, record: dict) -> Optional[DataItem]:
        """Process a record description."""
        level = record.get('level', 1)
        name = record.get('name', '').upper()
        
        if not name or name == 'FILLER':
            return None
            
        data_item = DataItem(
            name=name,
            level=level,
            data_type=CobolDataType.GROUP
        )
        
        # Process children
        for child in record.get('children', []):
            child_item = self._process_data_item(child, parent=data_item)
            if child_item:
                data_item.children.append(child_item)
        
        return data_item

    def _process_data_item(self, item: dict, parent: Optional[DataItem] = None, 
                         is_linkage: bool = False) -> Optional[DataItem]:
        """Process a data item and return a DataItem object."""
        level = item.get('level', 1)
        name = item.get('name', '').upper()
        
        if not name and 'FILLER' not in item.get('flags', []):
            return None
            
        # Determine data type
        data_type = self._determine_data_type(item)
        
        # Create data item
        data_item = DataItem(
            name=name or 'FILLER',
            level=level,
            data_type=data_type,
            pic_clause=item.get('PIC'), # Use 'PIC' key from AST
            occurs=item.get('OCCURS'), # Use 'OCCURS' key from AST
            redefines=item.get('REDEFINES'), # Use 'REDEFINES' key from AST
            value=item.get('VALUE'), # Use 'VALUE' key from AST
            usage=item.get('USAGE'), # Use 'USAGE' key from AST
            parent=parent,
            start_pos=item.get('start_pos'),
            end_pos=item.get('end_pos')
        )
        
        # Process children for group items, occurs, and redefines
        if data_type in [CobolDataType.GROUP, CobolDataType.OCCURS, CobolDataType.REDEFINES]:
            for child in item.get('children', []):
                child_item = self._process_data_item(child, parent=data_item)
                if child_item:
                    data_item.children.append(child_item)
        
        return data_item
    
    def _determine_data_type(self, item: dict) -> CobolDataType:
        """Determine the COBOL data type from an item's properties."""
        if 'OCCURS' in item:
            return CobolDataType.OCCURS
            
        if 'REDEFINES' in item:
            return CobolDataType.REDEFINES
            
        if 'PIC' in item:
            pic = item['PIC'].upper()
            if pic.startswith('X'):
                return CobolDataType.ALPHANUMERIC
            elif 'S' in pic and '9' in pic:
                return CobolDataType.SIGNED_NUMERIC
            elif '9' in pic:
                return CobolDataType.NUMERIC
        
        if 'USAGE' in item:
            usage = item['USAGE'].upper()
            if 'COMP-3' in usage:
                return CobolDataType.PACKED_DECIMAL
            elif 'COMP' in usage or 'BINARY' in usage:
                return CobolDataType.BINARY
            elif 'COMP-1' in usage or 'COMP-2' in usage:
                return CobolDataType.FLOATING_POINT
        
        return CobolDataType.GROUP

    def _process_procedure_division(self, node: dict) -> None:
        """Process the PROCEDURE DIVISION."""
        # TODO: Implement procedure division analysis
        pass

    def _to_dict(self) -> dict:
        """Convert the semantic model to a dictionary."""
        return {
            'data_division': {
                'records': [item.to_dict() for item in self.data_division.values()],
                'count': len(self.data_division)
            },
            'procedure_division': {
                'sections': list(self.procedure_division.keys()),
                'count': len(self.procedure_division)
            },
            'copybooks': {
                name: [item.to_dict() for item in items.values()]
                for name, items in self.copybooks.items()
            }
        }