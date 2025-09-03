"""
Test COBOL symbol extraction.
"""
import pytest
from pathlib import Path
from janus.parsers.cobol import (
    parse_cobol_file,
    parse_cobol_string
)

def test_symbol_extraction():
    """Test extraction of symbols from a COBOL program."""
    # Sample COBOL program with various constructs
    cobol_code = """
       IDENTIFICATION DIVISION.
       PROGRAM-ID. TESTPROG.
       AUTHOR. TESTER.

       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  CUSTOMER-RECORD.
           05  CUSTOMER-ID       PIC 9(5).
           05  CUSTOMER-NAME     PIC X(30).
           05  CUSTOMER-BALANCE  PIC 9(7)V99 COMP-3.

       77  WS-COUNTER          PIC 9(3) VALUE ZERO.
       77  WS-STATUS           PIC X(2).
          88  WS-STATUS-ACTIVE    VALUE 'AC'.
          88  WS-STATUS-INACTIVE  VALUE 'IN'.

       PROCEDURE DIVISION.
       MAIN-LOGIC SECTION.
       100-MAIN.
           DISPLAY "STARTING PROGRAM".
           PERFORM 200-PROCESS-RECORD
              UNTIL WS-COUNTER > 10.
           GOBACK.

       200-PROCESS-RECORD.
           ADD 1 TO WS-COUNTER.
           IF WS-STATUS = 'AC'
              DISPLAY "PROCESSING ACTIVE CUSTOMER"
           END-IF.
    """

    # Parse the COBOL code
    result = parse_cobol_string(cobol_code, "test.cbl")

    # Check program name
    assert result['symbols']['program'] == 'TESTPROG'

    # Check sections (stored as (name, line_number) tuples)
    sections = {name for name, _ in result['symbols']['sections']}
    assert 'MAIN-LOGIC' in sections

    # ✅ Fix: unpack (name, line_number) tuples for paragraphs
    paragraphs = {name for name, _ in result['symbols']['paragraphs']}
    assert '100-MAIN' in paragraphs
    assert '200-PROCESS-RECORD' in paragraphs


def test_parse_cobol_file():
    """Test parsing a COBOL file from disk."""
    # Create a temporary COBOL file
    test_file = Path("test_data") / "test_symbols.cbl"
    test_file.parent.mkdir(exist_ok=True)
    
    test_code = """
       IDENTIFICATION DIVISION.
       PROGRAM-ID. FILEPROG.
       
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY "HELLO FROM FILE".
           STOP RUN.
    """
    test_file.write_text(test_code)
    
    try:
        result = parse_cobol_file(str(test_file))
        assert result['symbols']['program'] == 'FILEPROG'
    finally:
        # Clean up
        test_file.unlink()
        test_file.parent.rmdir()

def test_empty_program():
    """Test parsing an empty COBOL program."""
    result = parse_cobol_string("", "empty.cbl")
    assert result['symbols']['program'] is None
    assert not result['symbols']['sections']
    assert not result['symbols']['paragraphs']
    assert not result['symbols']['data_items']
