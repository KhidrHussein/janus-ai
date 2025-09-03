#!/usr/bin/env python3
"""
Script to generate ANTLR4 parser and lexer from grammar files.
"""
import os
import sys
import subprocess
from pathlib import Path

def check_java_installed():
    """Check if Java is installed and available in PATH."""
    try:
        subprocess.run(['java', '-version'], 
                      stdout=subprocess.PIPE, 
                      stderr=subprocess.PIPE, 
                      check=True)
        return True
    except (subprocess.SubprocessError, FileNotFoundError):
        return False

def install_antlr_tools():
    """Install ANTLR4 tools if not already installed."""
    try:
        # Try to import antlr4_tools
        import antlr4_tools
        # Also try to import the antlr4 module to ensure it's properly installed
        import antlr4
        return True
    except ImportError as e:
        print(f"Required package not found: {e}")
        print("Installing required packages...")
        try:
            # Install both antlr4-tools and antlr4-python3-runtime
            subprocess.run([sys.executable, '-m', 'pip', 'install', 'antlr4-tools', 'antlr4-python3-runtime'], 
                         check=True)
            print("Required packages installed successfully.")
            return True
        except subprocess.CalledProcessError as e:
            print(f"Failed to install required packages: {e}")
            return False

def download_antlr_jar(jar_path):
    """Download the ANTLR JAR file if it doesn't exist."""
    import urllib.request
    import os
    
    jar_url = "https://www.antlr.org/download/antlr-4.13.1-complete.jar"
    
    # Create directory if it doesn't exist
    os.makedirs(os.path.dirname(jar_path), exist_ok=True)
    
    print(f"Downloading ANTLR JAR from {jar_url}...")
    try:
        urllib.request.urlretrieve(jar_url, jar_path)
        print(f"Downloaded ANTLR JAR to {jar_path}")
        return True
    except Exception as e:
        print(f"Failed to download ANTLR JAR: {e}")
        return False

def generate_parser():
    """Generate the ANTLR4 parser and lexer using Python runtime."""
    import os
    
    # Check Java installation
    if not check_java_installed():
        print("Error: Java is required but not found. Please install Java 8 or later and ensure it's in your PATH.")
        print("Note: Java appears to be installed but the script can't find it. Please ensure:")
        print("1. Java is properly installed")
        print("2. JAVA_HOME environment variable is set")
        print("3. %JAVA_HOME%\bin is in your PATH")
        print("4. You've restarted your terminal/IDE after making these changes")
        return 1
    
    # Ensure antlr4-tools is installed
    if not install_antlr_tools():
        print("Error: Failed to install required dependencies.")
        print("You can try installing them manually with:")
        print("pip install antlr4-tools antlr4-python3-runtime")
        return 1
    
    # Define the ANTLR JAR path
    antlr_jar = os.path.join(os.path.dirname(os.path.abspath(__file__)), "antlr-4.13.1-complete.jar")
    
    # Check if ANTLR JAR exists, if not try to download it
    if not os.path.exists(antlr_jar):
        print("ANTLR JAR not found. Attempting to download...")
        if not download_antlr_jar(antlr_jar):
            print("Failed to download ANTLR JAR. Please download it manually from:")
            print("https://www.antlr.org/download/antlr-4.13.1-complete.jar")
            print(f"And place it at: {antlr_jar}")
            return 1
    
    print("Generating parser and lexer...")
    
    try:
        import subprocess
        import sys
        import os
        
        # Define paths
        grammar_dir = Path("janus/parsers/cobol/antlr")
        output_dir = grammar_dir / "generated"
        
        # Create output directory if it doesn't exist
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Generate lexer
        lexer_file = grammar_dir / "COBOL85Lexer.g4"
        print(f"Generating lexer from {lexer_file}...")
        
        # Use the downloaded ANTLR JAR
        antlr4_cmd = ["java", "-jar", antlr_jar]
        
        # Add common arguments
        antlr4_cmd.extend([
            "-Dlanguage=Python3",
            "-o", str(output_dir),  # Separate -o and its value
            "-package", "janus.parsers.cobol.antlr.generated",
            "-no-listener",
            "-no-visitor"
        ])
        
        # Run lexer generation
        lexer_cmd = antlr4_cmd + [str(lexer_file)]
        print("Running command:", " ".join(lexer_cmd))
        result = subprocess.run(lexer_cmd, capture_output=True, text=True)
        
        if result.returncode != 0:
            print(f"Error generating lexer: {result.stderr}")
            return 1
        
        # Generate parser
        parser_file = grammar_dir / "COBOL85Parser.g4"
        print(f"\nGenerating parser from {parser_file}...")
        
        # Run parser generation
        parser_cmd = antlr4_cmd + [str(parser_file)]
        print("Running command:", " ".join(parser_cmd))
        result = subprocess.run(parser_cmd, capture_output=True, text=True)
        
        if result.returncode != 0:
            print(f"Error generating parser: {result.stderr}")
            return 1
        
        print("\nParser and lexer generated successfully!")
        print(f"Output directory: {output_dir.absolute()}")
        return 0
        
    except FileNotFoundError as e:
        print(f"Error: {e}")
        print("\nANTLR4 tool not found. Please ensure it's installed and in your PATH.")
        print("You can install it using:")
        print("1. pip install antlr4-tools")
        print("2. antlr4-tools --help  # This will download the ANTLR JAR file")
        return 1
    except Exception as e:
        print(f"\nError generating parser and lexer: {e}")
        print("\nTroubleshooting tips:")
        print("1. Ensure Java is installed and in your PATH (run 'java -version' to check)")
        print("2. Make sure the ANTLR JAR file is available")
        print("3. Check that the grammar files exist at the specified location")
        return 1

if __name__ == "__main__":
    generate_parser()
