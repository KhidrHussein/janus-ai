"""
Test case definition for the testing framework.
"""
from dataclasses import dataclass, field
from typing import Any, Dict, Type, TypeVar, Optional

T = TypeVar('T', bound='TestCase')

@dataclass
class TestCase:
    """Represents a single test case with input and expected output."""
    name: str
    description: str = ""
    input: Dict[str, Any] = field(default_factory=dict)
    expected_output: Dict[str, Any] = field(default_factory=dict)
    
    @classmethod
    def from_dict(cls: Type[T], data: Dict[str, Any]) -> T:
        """Create a TestCase from a dictionary."""
        return cls(
            name=data.get('name', 'Unnamed Test Case'),
            description=data.get('description', ''),
            input=data.get('input', {}),
            expected_output=data.get('expected_output', {})
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert the TestCase to a dictionary."""
        return {
            'name': self.name,
            'description': self.description,
            'input': self.input,
            'expected_output': self.expected_output
        }
