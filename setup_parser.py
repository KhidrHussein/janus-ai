#!/usr/bin/env python3
"""
Script to set up tree-sitter-cobol parser.
Run this once to download and compile the tree-sitter-cobol grammar.
"""
import os
import platform
import shutil
import sys
from pathlib import Path

# Directory to store the compiled grammar
BUILD_DIR = Path("build")
BUILD_DIR.mkdir(exist_ok=True)

# Path for the compiled library
LIB_PATH = BUILD_DIR / "languages.so"
LIB_DIR = Path(__file__).parent / "janus" / "lib"
LIB_DIR.mkdir(exist_ok=True, parents=True)

def copy_prebuilt_library():
    """Copy pre-built tree-sitter-cobol library to the build directory."""
    system = platform.system().lower()
    arch = platform.machine().lower()
    
    # Map platform to the appropriate library name
    lib_name = "languages"
    if system == "windows":
        lib_ext = "dll"
    elif system == "darwin":
        lib_ext = "dylib"
    else:  # linux
        lib_ext = "so"
    
    src_lib = LIB_DIR / f"{lib_name}.{lib_ext}"
    
    if not src_lib.exists():
        print(f"Error: Pre-built library not found at {src_lib}")
        print("Please ensure you have the pre-built tree-sitter-cobol library in the correct location.")
        return False
    
    # Copy the library to the build directory
    shutil.copy2(src_lib, LIB_PATH)
    print(f"Copied pre-built library to {LIB_PATH}")
    return True

def main():
    print("Setting up tree-sitter-cobol parser...")
    
    # Try to use pre-built library first
    if copy_prebuilt_library():
        print("\nSetup completed successfully!")
        print(f"Parser library is available at: {LIB_PATH}")
        return 0
    
    print("\nSetup completed with warnings. Some features may not be available.")
    print("To enable full functionality, please install the required build tools:")
    print("  - Windows: Install Visual Studio Build Tools with C++ workload")
    print("  - macOS: Install Xcode Command Line Tools")
    print("  - Linux: Install build-essential, python3-dev")
    return 1

if __name__ == "__main__":
    sys.exit(main())
