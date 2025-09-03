"""Tests for the dependency graph module."""
import unittest
from pathlib import Path
from unittest.mock import MagicMock

from janus.orchestrator.contracts import ASTEnvelope, FileType
from janus.agents.dependency_graph import DependencyGraph, ProgramNode


class TestDependencyGraph(unittest.TestCase):
    """Test cases for the DependencyGraph class."""

    def setUp(self):
        """Set up test fixtures."""
        self.graph = DependencyGraph()

    def test_add_program(self):
        """Test adding a program to the graph."""
        # Create a mock AST envelope
        ast = {
            'program_name': 'TESTPROG',
            'calls': ['CALLED1', 'CALLED2'],
            'copy_statements': ['COPY1', 'COPY2'],
            'procedure_division': {
                'move_statements': [
                    {'target': 'WS-VAR1'},
                    {'target': 'WS-VAR2'}
                ]
            }
        }
        envelope = ASTEnvelope(
            path='/path/to/program.cbl',
            ast=ast,
            symbols={}
        )

        # Add the program to the graph
        self.graph.add_program(envelope, FileType.program)

        # Verify the program was added correctly
        self.assertIn('TESTPROG', self.graph.programs)
        node = self.graph.programs['TESTPROG']
        self.assertEqual(node.name, 'TESTPROG')
        self.assertEqual(node.path, '/path/to/program.cbl')
        self.assertEqual(node.file_type, FileType.program)
        self.assertEqual(node.calls, {'CALLED1', 'CALLED2'})
        self.assertEqual(node.uses_copybooks, {'COPY1', 'COPY2'})
        self.assertEqual(node.data_dependencies, {'WS-VAR1', 'WS-VAR2'})

    def test_get_callers_and_callees(self):
        """Test getting callers and callees of a program."""
        # Add some programs to the graph
        program1 = ProgramNode('PROG1', '/path/to/prog1.cbl', FileType.program)
        program1.calls.add('PROG2')
        program1.calls.add('PROG3')
        
        program2 = ProgramNode('PROG2', '/path/to/prog2.cbl', FileType.program)
        program2.calls.add('PROG3')
        program2.called_by.add('PROG1')
        
        program3 = ProgramNode('PROG3', '/path/to/prog3.cbl', FileType.program)
        program3.called_by.update(['PROG1', 'PROG2'])
        
        self.graph.programs = {
            'PROG1': program1,
            'PROG2': program2,
            'PROG3': program3
        }

        # Test get_callees
        self.assertEqual(set(self.graph.get_callees('PROG1')), {'PROG2', 'PROG3'})
        self.assertEqual(set(self.graph.get_callees('PROG2')), {'PROG3'})
        self.assertEqual(set(self.graph.get_callees('PROG3')), set())
        self.assertEqual(set(self.graph.get_callees('NONEXISTENT')), set())

        # Test get_callers
        self.assertEqual(set(self.graph.get_callers('PROG1')), set())
        self.assertEqual(set(self.graph.get_callers('PROG2')), {'PROG1'})
        self.assertEqual(set(self.graph.get_callers('PROG3')), {'PROG1', 'PROG2'})
        self.assertEqual(set(self.graph.get_callers('NONEXISTENT')), set())

    def test_find_circular_dependencies(self):
        """Test finding circular dependencies."""
        # Create a graph with a cycle: A -> B -> C -> A
        program_a = ProgramNode('A', '/path/to/a.cbl', FileType.program)
        program_b = ProgramNode('B', '/path/to/b.cbl', FileType.program)
        program_c = ProgramNode('C', '/path/to/c.cbl', FileType.program)
        
        program_a.calls.add('B')
        program_b.calls.add('C')
        program_c.calls.add('A')
        
        program_b.called_by.add('A')
        program_c.called_by.add('B')
        program_a.called_by.add('C')
        
        self.graph.programs = {
            'A': program_a,
            'B': program_b,
            'C': program_c
        }

        # Find cycles
        cycles = self.graph.find_circular_dependencies()
        
        # We should find one cycle with A, B, C in some order
        self.assertEqual(len(cycles), 1)
        cycle = cycles[0]
        self.assertEqual(len(cycle), 4)  # A -> B -> C -> A
        self.assertEqual(set(cycle), {'A', 'B', 'C'})
        self.assertEqual(cycle[0], cycle[-1])  # Cycle should start and end with the same node

    def test_serialization(self):
        """Test serialization and deserialization of the graph."""
        # Create a simple graph
        program = ProgramNode('SERIAL', '/path/to/serial.cbl', FileType.program)
        program.calls.add('OTHER')
        program.uses_copybooks.add('COPY1')
        program.data_dependencies.add('WS-VAR')
        
        self.graph.programs['SERIAL'] = program
        self.graph.copybooks['COPY1'] = ['SERIAL']

        # Convert to dict and back
        graph_dict = self.graph.to_dict()
        new_graph = DependencyGraph.from_dict(graph_dict)
        
        # Verify the new graph is equivalent
        self.assertEqual(len(new_graph.programs), 1)
        self.assertIn('SERIAL', new_graph.programs)
        
        new_program = new_graph.programs['SERIAL']
        self.assertEqual(new_program.name, 'SERIAL')
        self.assertEqual(new_program.path, '/path/to/serial.cbl')
        self.assertEqual(new_program.file_type, FileType.program)
        self.assertEqual(new_program.calls, {'OTHER'})
        self.assertEqual(new_program.uses_copybooks, {'COPY1'})
        self.assertEqual(new_program.data_dependencies, {'WS-VAR'})
        
        # Verify copybooks
        self.assertEqual(new_graph.copybooks['COPY1'], ['SERIAL'])

    def test_extract_program_name(self):
        """Test program name extraction from AST and path."""
        # Test with program_name in AST
        ast_with_name = {'program_name': 'NAMEDPROG'}
        envelope = ASTEnvelope(path='/any/path', ast=ast_with_name, symbols={})
        self.graph.add_program(envelope, FileType.program)
        self.assertIn('NAMEDPROG', self.graph.programs)
        
        # Test without program_name in AST (should use filename)
        ast_without_name = {}
        envelope = ASTEnvelope(path='/path/to/FILENAMEPROG.cbl', ast=ast_without_name, symbols={})
        self.graph.add_program(envelope, FileType.program)
        self.assertIn('FILENAMEPROG', self.graph.programs)


if __name__ == '__main__':
    unittest.main()
