import pytest
from pathlib import Path
from janus.agents.parser_cobol import COBOLParserAgent
from janus.orchestrator.contracts import ASTEnvelope

# Sample COBOL program for testing
SAMPLE_COBOL = """       IDENTIFICATION DIVISION.
       PROGRAM-ID. HELLO.
       ENVIRONMENT DIVISION.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  WS-NAME PIC X(10) VALUE 'WORLD'.
       PROCEDURE DIVISION.
       MAIN-PARA.
           DISPLAY "HELLO " WS-NAME.
           STOP RUN.
"""

def test_parse_cobol_file(tmp_path):
    # Create a temporary COBOL file
    cobol_file = tmp_path / "test.cob"
    cobol_file.write_text(SAMPLE_COBOL)
    
    # Initialize the parser
    parser = COBOLParserAgent()
    
    # Parse the file
    result = parser.parse_file(cobol_file)
    
    # Verify the result is an ASTEnvelope
    assert isinstance(result, ASTEnvelope)
    
    # Verify the path is set correctly
    assert result.path == str(cobol_file.absolute())
    
    # Verify the AST has the expected structure
    assert 'type' in result.ast
    assert 'body' in result.ast
    assert 'success' in result.ast
    
    # Verify symbols were extracted
    assert 'program_name' in result.symbols
    assert result.symbols['program_name'] == 'HELLO'
    
    # Verify data items were extracted
    assert 'data_items' in result.symbols
    assert 'WS-NAME' in result.symbols['data_items']
    
    # Verify sections and paragraphs
    assert 'sections' in result.symbols
    assert 'paragraphs' in result.symbols
    assert 'MAIN-PARA' in result.symbols['paragraphs']

def test_parse_cobol_string():
    # Initialize the parser
    parser = COBOLParserAgent()
    
    # Parse the COBOL string
    result = parser.parse_string(SAMPLE_COBOL, "test.cob")
    
    # Verify the result is an ASTEnvelope
    assert isinstance(result, ASTEnvelope)
    
    # Verify the AST has the expected structure
    assert 'type' in result.ast
    assert 'body' in result.ast
    assert 'success' in result.ast
    
    # Verify symbols were extracted
    assert 'program_name' in result.symbols
    assert result.symbols['program_name'] == 'HELLO'
