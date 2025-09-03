#!/usr/bin/env python3
"""
Test script for the COBOL parser with tree-sitter integration.
"""
import sys
import json
from pathlib import Path

# Add the project root to the Python path
sys.path.append(str(Path(__file__).parent))

from janus.agents.parser_cobol import parse_file, PARSER_AVAILABLE

def main():
    if not PARSER_AVAILABLE:
        print("Error: tree-sitter-cobol is not available.")
        print("Please run 'python setup_parser.py' first to set up the parser.")
        return 1
    
    # Test with the sample COBOL files
    samples_dir = Path("samples/cobol")
    if not samples_dir.exists():
        print(f"Error: Samples directory not found at {samples_dir}")
        return 1
    
    # Process each COBOL file in the samples directory
    for cobol_file in samples_dir.glob("*.cob"):
        print(f"\n{'=' * 80}")
        print(f"Processing: {cobol_file}")
        print("=" * 80)
        
        try:
            # Parse the file
            result = parse_file(cobol_file)
            
            # Print basic info
            print(f"\nProgram ID: {result.ast.get('name', 'UNKNOWN')}")
            
            # Print divisions
            print("\nDivisions:")
            for div in result.ast.get('divisions', []):
                print(f"  - {div}")
            
            # Print sections and paragraphs if available
            if 'sections' in result.ast and result.ast['sections']:
                print("\nSections:")
                for section in result.ast['sections']:
                    print(f"  - {section}")
            
            if 'paragraphs' in result.ast and result.ast['paragraphs']:
                print("\nParagraphs:")
                for para in result.ast['paragraphs']:
                    print(f"  - {para}")
            
            # Print a sample of the full AST (first few nodes)
            print("\nAST Preview (first 3 nodes):")
            if 'ast' in result.ast and 'children' in result.ast['ast']:
                for i, node in enumerate(result.ast['ast']['children'][:3], 1):
                    print(f"\nNode {i}:")
                    print(f"  Type: {node.get('type', 'N/A')}")
                    print(f"  Text: {node.get('text', 'N/A')[:100]}...")
            
            # Save full AST to file for inspection
            output_file = cobol_file.with_suffix(".ast.json")
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(result.ast, f, indent=2, default=str)
            print(f"\nFull AST saved to: {output_file}")
            
        except Exception as e:
            print(f"Error processing {cobol_file}: {e}", file=sys.stderr)
            import traceback
            traceback.print_exc()
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
