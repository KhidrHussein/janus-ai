"""Tests for the semantic extractor module."""
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from janus.orchestrator.contracts import ASTEnvelope, FileType
from janus.agents.semantic_extractor import SemanticExtractor, DataItem, CobolDataType


class TestSemanticExtractor(unittest.TestCase):
    """Test cases for the SemanticExtractor class."""

    def setUp(self):
        """Set up test fixtures."""
        self.extractor = SemanticExtractor()
        
    def test_extract_basic_data_division(self):
        """Test extracting a basic DATA DIVISION."""
        ast = {
            'type': 'program',
            'data_division': {
                'type': 'data_division',
                'sections': [
                    {
                        'type': 'working_storage_section',
                        'items': [
                            {
                                'level': 1,
                                'name': 'WS-COUNT',
                                'PIC': '9(5)',
                                'VALUE': '0',
                                'start_pos': (10, 5),
                                'end_pos': (10, 30)
                            },
                            {
                                'level': 1,
                                'name': 'WS-NAME',
                                'PIC': 'X(30)',
                                'start_pos': (11, 5),
                                'end_pos': (11, 40)
                            }
                        ]
                    }
                ]
            }
        }
        
        result = self.extractor.extract(ASTEnvelope(path='test.cbl', ast=ast, symbols={}))
        
        # Verify data division was processed
        self.assertEqual(len(self.extractor.data_division), 2)
        self.assertIn('WS-COUNT', [item.name for item in self.extractor.data_division.values() if item.name == 'WS-COUNT'])
        self.assertIn('WS-NAME', [item.name for item in self.extractor.data_division.values() if item.name == 'WS-NAME'])
        
        # Verify data types
        count_item = next(item for item in self.extractor.data_division.values() if item.name == 'WS-COUNT')
        self.assertEqual(count_item.data_type, CobolDataType.NUMERIC)
        self.assertEqual(count_item.pic_clause, '9(5)')
        self.assertEqual(count_item.value, '0')
        
        name_item = next(item for item in self.extractor.data_division.values() if item.name == 'WS-NAME')
        self.assertEqual(name_item.data_type, CobolDataType.ALPHANUMERIC)
        self.assertEqual(name_item.pic_clause, 'X(30)')
    
    def test_group_items(self):
        """Test processing of group items."""
        ast = {
            'type': 'program',
            'data_division': {
                'type': 'data_division',
                'sections': [
                    {
                        'type': 'working_storage_section',
                        'items': [
                            {
                                'level': 1,
                                'name': 'CUSTOMER-RECORD',
                                'start_pos': (10, 5),
                                'end_pos': (13, 30),
                                'children': [
                                    {
                                        'level': 5,
                                        'name': 'CUST-ID',
                                        'PIC': '9(10)',
                                        'start_pos': (11, 10),
                                        'end_pos': (11, 30)
                                    },
                                    {
                                        'level': 5,
                                        'name': 'CUST-NAME',
                                        'PIC': 'X(50)',
                                        'start_pos': (12, 10),
                                        'end_pos': (12, 50)
                                    }
                                ]
                            }
                        ]
                    }
                ]
            }
        }
        
        result = self.extractor.extract(ASTEnvelope(path='test.cbl', ast=ast, symbols={}))
        
        # Verify group item
        group_items = [item for item in self.extractor.data_division.values() 
                      if item.name == 'CUSTOMER-RECORD']
        self.assertGreater(len(group_items), 0, "CUSTOMER-RECORD not found in data division")
        group_item = group_items[0]
        
        self.assertEqual(group_item.data_type, CobolDataType.GROUP)
        self.assertEqual(len(group_item.children), 2)
        self.assertEqual({child.name for child in group_item.children}, 
                        {'CUST-ID', 'CUST-NAME'})
    
    def test_occurs_clause(self):
        """Test processing of OCCURS clause."""
        ast = {
            'type': 'program',
            'data_division': {
                'type': 'data_division',
                'sections': [
                    {
                        'type': 'working_storage_section',
                        'items': [
                            {
                                'level': 1,
                                'name': 'MONTHLY-TOTALS',
                                'PIC': '9(7)V99',
                                'OCCURS': '12',
                                'start_pos': (10, 5),
                                'end_pos': (10, 40)
                            }
                        ]
                    }
                ]
            }
        }
        
        result = self.extractor.extract(ASTEnvelope(path='test.cbl', ast=ast, symbols={}))
        
        # Verify OCCURS item
        array_items = [item for item in self.extractor.data_division.values() 
                      if item.name == 'MONTHLY-TOTALS']
        self.assertGreater(len(array_items), 0, "MONTHLY-TOTALS not found in data division")
        array_item = array_items[0]
        
        self.assertEqual(array_item.data_type, CobolDataType.OCCURS)
        self.assertEqual(array_item.occurs, '12')
        self.assertEqual(array_item.pic_clause, '9(7)V99')
    
    def test_redefines_clause(self):
        """Test processing of REDEFINES clause."""
        ast = {
            'type': 'program',
            'data_division': {
                'type': 'data_division',
                'sections': [
                    {
                        'type': 'working_storage_section',
                        'items': [
                            {
                                'level': 1,
                                'name': 'CUSTOMER-INFO',
                                'PIC': 'X(100)',
                                'start_pos': (10, 5),
                                'end_pos': (10, 40)
                            },
                            {
                                'level': 1,
                                'name': 'CUSTOMER-DETAILS',
                                'REDEFINES': 'CUSTOMER-INFO',
                                'start_pos': (11, 5),
                                'end_pos': (15, 40),
                                'children': [
                                    {
                                        'level': 5,
                                        'name': 'CUST-ID',
                                        'PIC': '9(10)',
                                        'start_pos': (12, 10),
                                        'end_pos': (12, 30)
                                    },
                                    {
                                        'level': 5,
                                        'name': 'CUST-NAME',
                                        'PIC': 'X(50)',
                                        'start_pos': (13, 10),
                                        'end_pos': (13, 50)
                                    }
                                ]
                            }
                        ]
                    }
                ]
            }
        }
        
        result = self.extractor.extract(ASTEnvelope(path='test.cbl', ast=ast, symbols={}))
        
        # Verify REDEFINES item
        redefines_items = [item for item in self.extractor.data_division.values() 
                          if item.name == 'CUSTOMER-DETAILS']
        self.assertGreater(len(redefines_items), 0, "CUSTOMER-DETAILS not found in data division")
        redefines_item = redefines_items[0]
        
        self.assertEqual(redefines_item.data_type, CobolDataType.REDEFINES)
        self.assertEqual(redefines_item.redefines, 'CUSTOMER-INFO')
        self.assertEqual(len(redefines_item.children), 2)
        
    def test_data_item_serialization(self):
        """Test serialization and deserialization of DataItem."""
        # Create a complex data item
        parent = DataItem(
            name='PARENT',
            level=1,
            data_type=CobolDataType.GROUP,
            start_pos=(10, 5),
            end_pos=(20, 30)
        )
        
        child1 = DataItem(
            name='CHILD1',
            level=5,
            data_type=CobolDataType.NUMERIC,
            pic_clause='9(5)',
            parent=parent,
            start_pos=(11, 10),
            end_pos=(11, 30)
        )
        
        child2 = DataItem(
            name='CHILD2',
            level=5,
            data_type=CobolDataType.ALPHANUMERIC,
            pic_clause='X(10)',
            parent=parent,
            start_pos=(12, 10),
            end_pos=(12, 30)
        )
        
        parent.children = [child1, child2]
        
        # Convert to dict and back
        data = parent.to_dict()
        new_item = DataItem.from_dict(data)
        
        # Verify all properties were preserved
        self.assertEqual(new_item.name, 'PARENT')
        self.assertEqual(new_item.level, 1)
        self.assertEqual(new_item.data_type, CobolDataType.GROUP)
        self.assertEqual(new_item.start_pos, (10, 5))
        self.assertEqual(new_item.end_pos, (20, 30))
        
        # Verify children
        self.assertEqual(len(new_item.children), 2)
        self.assertEqual(new_item.children[0].name, 'CHILD1')
        self.assertEqual(new_item.children[0].data_type, CobolDataType.NUMERIC)
        self.assertEqual(new_item.children[0].pic_clause, '9(5)')
        self.assertEqual(new_item.children[1].name, 'CHILD2')
        self.assertEqual(new_item.children[1].data_type, CobolDataType.ALPHANUMERIC)
        self.assertEqual(new_item.children[1].pic_clause, 'X(10)')
        
        # Verify parent references
        self.assertIsNone(new_item.parent)
        self.assertIs(new_item.children[0].parent, new_item)
        self.assertIs(new_item.children[1].parent, new_item)


if __name__ == '__main__':
    unittest.main()
