"""
Java code post-processor for cleaning and formatting generated Java code.

Uses javalang for parsing and manipulating Java source code.
"""
from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Set, Union, Tuple, Any

import javalang
from javalang.parser import JavaSyntaxError
from javalang.tree import CompilationUnit, Node, ReferenceType, ClassDeclaration

logger = logging.getLogger(__name__)

@dataclass
class JavaProcessorConfig:
    """Configuration options for Java code processing."""
    max_line_length: int = 100
    use_final_fields: bool = True
    use_final_locals: bool = False
    use_blocks_in_if: bool = True
    sort_members: bool = True
    remove_unused_imports: bool = True
    organize_imports: bool = True
    indent_size: int = 4
    newline: str = '\n'

class JavaPostProcessor:
    """Post-processes generated Java code for better style and consistency."""
    
    def __init__(self, config: Optional[JavaProcessorConfig] = None):
        """Initialize with optional configuration."""
        self.config = config or JavaProcessorConfig()
    
    def process_code(self, code: str, filename: str = "<string>") -> str:
        """Process a string containing Java source code."""
        try:
            # Parse the Java code
            tree = javalang.parse.parse(code)
            
            # Process imports if needed
            if self.config.remove_unused_imports or self.config.organize_imports:
                code = self._process_imports(code, tree)
                
            # TODO: Add more processing steps
            
            return code
            
        except JavaSyntaxError as e:
            logger.warning(f"Syntax error in {filename}: {e}. Processing as text.")
            return code
        except Exception as e:
            logger.error(f"Error processing Java code in {filename}: {e}")
            raise
    
    def process_file(self, filepath: Union[str, Path]) -> bool:
        """Process a Java source file in place."""
        path = Path(filepath)
        if not path.exists() or not path.is_file():
            logger.error(f"File not found: {path}")
            return False
            
        try:
            # Read the file
            with open(path, 'r', encoding='utf-8') as f:
                original = f.read()
            
            # Process the code
            processed = self.process_code(original, str(path))
            
            # Write back if changed
            if processed != original:
                with open(path, 'w', encoding='utf-8', newline='\n') as f:
                    f.write(processed)
                return True
            return False
            
        except JavaSyntaxError as e:
            logger.warning(f"Syntax error in {path}: {e}")
            return False
        except Exception as e:
            logger.error(f"Error processing file {path}: {e}")
            return False

    def _get_used_types(self, tree: CompilationUnit) -> Set[str]:
        """Traverse the AST to find all simple type names used in the code."""
        used_types = set()
        
        for path, node in tree:
            # Check for type references
            if isinstance(node, ReferenceType):
                used_types.add(node.name)
            
            # Special handling for class declarations to get name and implemented/extended types
            if isinstance(node, ClassDeclaration):
                used_types.add(node.name)
                if node.extends:
                    used_types.add(node.extends.name)
                if node.implements:
                    for imp in node.implements:
                        used_types.add(imp.name)
        
        return used_types

    def _process_imports(self, code: str, tree: CompilationUnit) -> str:
        """Process and organize imports in the Java source code."""
        lines = code.splitlines()
        
        # Find the start of the code body (after package and imports)
        body_start_line = 0
        found_section = False
        
        for i, line in enumerate(lines):
            stripped_line = line.strip()
            if stripped_line.startswith(('package', 'import')):
                found_section = True
            elif found_section and stripped_line and not stripped_line.startswith('//'):
                body_start_line = i
                break
            elif not found_section and stripped_line:
                body_start_line = i
                break

        body_lines = lines[body_start_line:]
        
        # Get all used types from the AST
        used_types = self._get_used_types(tree)

        # Filter and sort imports
        kept_imports = []
        imports_to_process = tree.imports if tree.imports else []
        for imp in imports_to_process:
            if self.config.remove_unused_imports:
                import_name = imp.path.split('.')[-1]
                if import_name not in used_types:
                    continue
            kept_imports.append(f"import {imp.path};")

        # Reconstruct the code
        result = []
        if tree.package:
            result.append(f"package {tree.package.name};")
            
        if tree.package and kept_imports:
            result.append("")

        for imp in sorted(kept_imports):
            result.append(imp)
            
        if kept_imports:
            result.append("")

        result.extend(body_lines)
        
        return '\n'.join(result)

def process_java_file(filepath: Union[str, Path], **kwargs) -> bool:
    """Helper function to process a single Java file."""
    processor = JavaPostProcessor(JavaProcessorConfig(**kwargs))
    return processor.process_file(filepath)


def process_java_directory(directory: Union[str, Path], **kwargs) -> Dict[str, bool]:
    """Process all Java files in a directory recursively."""
    directory = Path(directory)
    if not directory.is_dir():
        raise ValueError(f"Not a directory: {directory}")
    
    processor = JavaPostProcessor(JavaProcessorConfig(**kwargs))
    results = {}
    
    for java_file in directory.rglob("*.java"):
        results[str(java_file)] = processor.process_file(java_file)
    
    return results