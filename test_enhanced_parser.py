#!/usr/bin/env python3
"""
Test script for the enhanced COBOL parser.
"""
import sys
from pathlib import Path
from antlr4 import FileStream, CommonTokenStream

# Add the generated parser to the Python path
sys.path.append(str(Path(__file__).parent / "janus" / "parsers" / "cobol" / "antlr" / "generated"))

from COBOL85Lexer import COBOL85Lexer
from COBOL85Parser import COBOL85Parser
from COBOL85Listener import COBOL85Listener

def parse_cobol_file(file_path):
    """Parse a COBOL file and print the parse tree."""
    # Read the input file
    input_stream = FileStream(file_path, encoding='utf-8')
    
    # Create lexer and parser
    lexer = COBOL85Lexer(input_stream)
    stream = CommonTokenStream(lexer)
    parser = COBOL85Parser(stream)
    
    # Parse the input
    tree = parser.startRule()
    
    # Print the parse tree
    print("Parse tree:")
    print(tree.toStringTree(recog=parser))

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python test_enhanced_parser.py <cobol_file>")
        sys.exit(1)
    
    cobol_file = sys.argv[1]
    if not Path(cobol_file).exists():
        print(f"Error: File '{cobol_file}' not found")
        sys.exit(1)
    
    parse_cobol_file(cobol_file)
