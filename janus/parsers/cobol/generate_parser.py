#!/usr/bin/env python3
"""
Script to generate the ANTLR4 parser for COBOL.
"""
import os
import subprocess
import sys
from pathlib import Path

def generate_parser():
    """Generate the ANTLR4 parser from the grammar files."""
    # Get the directory of this script
    script_dir = Path(__file__).parent
    antlr_dir = script_dir / "antlr"
    generated_dir = antlr_dir / "generated"
    
    # Create the generated directory if it doesn't exist
    generated_dir.mkdir(exist_ok=True)
    
    # Check if ANTLR4 is installed
    try:
        subprocess.run(["antlr4"], capture_output=True, check=True)
    except (subprocess.SubprocessError, FileNotFoundError):
        print("Error: ANTLR4 is not installed or not in PATH.")
        print("Please install ANTLR4 and add it to your PATH.")
        print("You can download it from: https://www.antlr.org/download.html")
        return False
    
    # Change to the antlr directory
    os.chdir(antlr_dir)
    
    # Generate the lexer and parser
    try:
        # Generate lexer
        subprocess.run([
            "antlr4",
            "-Dlanguage=Python3",
            "-o", str(generated_dir),
            "-visitor",  # Generate parse tree visitor
            "-listener",  # Generate parse tree listener
            "COBOL85Lexer.g4"
        ], check=True)
        
        # Generate parser
        subprocess.run([
            "antlr4",
            "-Dlanguage=Python3",
            "-o", str(generated_dir),
            "-visitor",  # Generate parse tree visitor
            "-listener",  # Generate parse tree listener
            "-lib", str(generated_dir),  # Look for tokens in the generated directory
            "COBOL85Parser.g4"
        ], check=True)
        
        print("Successfully generated COBOL parser in:")
        print(f"  {generated_dir}")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"Error generating parser: {e}")
        print(f"Command output: {e.output.decode() if e.output else ''}")
        return False

if __name__ == "__main__":
    if generate_parser():
        sys.exit(0)
    else:
        sys.exit(1)
