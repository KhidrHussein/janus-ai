import subprocess
import sys
from pathlib import Path

# Get the project root
PROJECT_ROOT = Path(__file__).resolve().parent.parent

def run(cmd: list[str], cwd: Path, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True, check=check)

def test_antlr_parser_integration():
    """Test that the ANTLR parser can parse COBOL files."""
    # Path to a sample COBOL file
    sample_path = PROJECT_ROOT / "samples" / "cobol" / "HELLOW.cob"
    
    # Ensure the sample file exists
    if not sample_path.exists():
        sample_path.parent.mkdir(parents=True, exist_ok=True)
        sample_path.write_text("""
       IDENTIFICATION DIVISION.
       PROGRAM-ID. HELLOW.
       PROCEDURE DIVISION.
           DISPLAY 'Hello, World!'
           STOP RUN.
""")
    
    # Import the parser
    from janus.parsers.cobol import parse_cobol_file
    
    # Parse the file
    result = parse_cobol_file(str(sample_path))
    
    # Verify the result
    assert result is not None
    assert 'ast' in result
    assert 'symbols' in result
    
    # Check that we extracted the program name
    assert 'program' in result['symbols']
    assert result['symbols']['program'] == 'HELLOW'
