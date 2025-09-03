"""
COBOL parser with WebAssembly fallback to native Python implementation.
"""
import json
import logging
import re
from pathlib import Path
from typing import Dict, Any, List, Optional

# Configure logging
logger = logging.getLogger(__name__)

# Use native Python parser by default
PARSER_AVAILABLE = True

# Regular expressions for parsing COBOL
PROGRAM_ID_PATTERN = re.compile(r'\bPROGRAM-ID\s*\.\s*([A-Z0-9_-]+)\s*\.', re.IGNORECASE)
SECTION_PATTERN = re.compile(r'\b([A-Z0-9_-]+)\s+SECTION\s*\.', re.IGNORECASE)
PARAGRAPH_PATTERN = re.compile(r'\b([A-Z0-9_-]+)\s*\.', re.IGNORECASE)
IGNORED_KEYWORDS = {
    'PROGRAM-ID', 'AUTHOR', 'DATE-COMPILED', 'PROCEDURE',
    'DATA', 'IDENTIFICATION', 'ENVIRONMENT', 'DIVISION', 'SECTION'
}

def init_parser():
    """Initialize the parser (no-op for native implementation)."""
    return True

def parse_with_wasm(code: str) -> Dict[str, Any]:
    """
    Parse COBOL code using the native Python parser.
    
    Args:
        code: The COBOL source code to parse
        
    Returns:
        Dictionary containing 'ast' and 'symbols' keys with parsing results
    """
    return _fallback_parse(code)

def _fallback_parse(code: str) -> Dict[str, Any]:
    """Fallback to simple regex parsing if WebAssembly parser fails."""
    import re
    
    # Simple AST structure
    ast = {
        "type": "program",
        "children": []
    }
    
    # Simple symbol extraction
    symbols = {
        "program": "UNKNOWN",
        "sections": [],
        "paragraphs": []
    }
    
    # Try to extract program ID
    program_id_match = re.search(r'\bPROGRAM-ID\s*\.\s*([A-Z0-9_-]+)\s*\.', code, re.IGNORECASE)
    if program_id_match:
        symbols["program"] = program_id_match.group(1)
    
    # Extract sections and paragraphs
    section_matches = re.finditer(r'\b([A-Z0-9_-]+)\s+SECTION\s*\.', code, re.IGNORECASE)
    for match in section_matches:
        symbols["sections"].append(match.group(1))
    
    paragraph_matches = re.finditer(r'\b([A-Z0-9_-]+)\s*\.', code, re.IGNORECASE)
    for match in paragraph_matches:
        if not re.match(r'^(PROGRAM-ID|AUTHOR|DATE-COMPILED|PROCEDURE|DATA|IDENTIFICATION|ENVIRONMENT|DIVISION|SECTION)$', match.group(1), re.IGNORECASE):
            symbols["paragraphs"].append(match.group(1))
    
    return {
        "ast": ast,
        "symbols": symbols
    }

# For testing
if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        with open(sys.argv[1], 'r', encoding='utf-8') as f:
            source = f.read()
    else:
        source = """
        IDENTIFICATION DIVISION.
        PROGRAM-ID. HELLOWORLD.
        
        PROCEDURE DIVISION.
            DISPLAY "Hello, World!".
            STOP RUN.
        """
    
    try:
        # Initialize the parser
        init_parser()
        
        # Parse the source code
        result = parse_with_wasm(source)
        
        # Print the result
        print(json.dumps(result, indent=2))
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
