#!/usr/bin/env python3
"""
Generate ANTLR4 parser for COBOL.

This script generates the Python parser code from the ANTLR4 grammar files
using the antlr4-tools package.
"""
import os
import subprocess
import sys
from pathlib import Path

def main():
    """Generate the ANTLR4 parser."""
    # Get the project root directory
    project_root = Path(__file__).parent
    antlr_dir = project_root / "janus" / "parsers" / "cobol" / "antlr"
    generated_dir = antlr_dir / "generated"
    
    # Create the generated directory if it doesn't exist
    generated_dir.mkdir(exist_ok=True, parents=True)
    
    # Check if antlr4 command is available
    try:
        result = subprocess.run(["antlr4"], capture_output=True, text=True)
        if "ANTLR Parser Generator" not in result.stderr:
            print("Error: antlr4 command is not properly installed.")
            print("Please install it with: pip install antlr4-tools")
            return 1
    except FileNotFoundError:
        print("Error: antlr4 command is not in PATH.")
        print("Please install it with: pip install antlr4-tools")
        return 1
    
    # Change to the antlr directory
    os.chdir(antlr_dir)
    
    # Generate the lexer and parser using antlr4 command
    try:
        print("Generating lexer and parser...")
        
        # Change to the antlr directory
        os.chdir(antlr_dir)
        
        # Create the output directory if it doesn't exist
        generated_dir.mkdir(parents=True, exist_ok=True)
        
        # Generate lexer and parser with a single command
        cmd = [
            "antlr4",
            "-Dlanguage=Python3",
            "-o", str(generated_dir),
            "-visitor",
            "-no-listener",
            "COBOL85Lexer.g4",
            "COBOL85Parser.g4"
        ]
        
        # Run the command
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            print(f"Error generating parser: {result.stderr}")
            return 1
        
        # Create an __init__.py file in the generated directory
        (generated_dir / "__init__.py").touch(exist_ok=True)
        
        print("\nSuccessfully generated COBOL parser in:")
        print(f"  {generated_dir}")
        
        return 0
        
    except subprocess.CalledProcessError as e:
        print(f"\nError generating parser: {e}")
        if e.stderr:
            print(e.stderr.decode())
        return 1

if __name__ == "__main__":
    sys.exit(main())
