# Pre-built Tree-sitter Libraries

This directory should contain pre-built tree-sitter language libraries for different platforms.

## Supported Platforms

- Windows: `languages.dll`
- macOS: `languages.dylib`
- Linux: `languages.so`

## Building from Source (for developers)

If you need to build the tree-sitter libraries from source:

1. Install build tools:
   - **Windows**: Install [Visual Studio Build Tools](https://visualstudio.microsoft.com/visual-cpp-build-tools/) with C++ workload
   - **macOS**: Install Xcode Command Line Tools: `xcode-select --install`
   - **Linux**: Install build essentials: `sudo apt-get install build-essential python3-dev`

2. Clone the tree-sitter-cobol repository:
   ```bash
   git clone --depth 1 https://github.com/glayzzle/tree-sitter-cobol build/tree-sitter-cobol
   ```

3. Build the library:
   ```python
   from tree_sitter import Language, Parser
   
   Language.build_library(
       'build/languages.so',
       ['build/tree-sitter-cobol']
   )
   ```

4. Copy the built library to this directory with the appropriate extension for your platform.
