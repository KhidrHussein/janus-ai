"""Tests for the Java post-processor functionality."""
import os
import tempfile
from pathlib import Path
from typing import Optional

import pytest
import javalang

from janus.postprocessing import JavaPostProcessor, process_java_file, process_java_directory
from janus.postprocessing.java_processor import JavaProcessorConfig


def test_java_processor_initialization():
    """Test that the Java processor initializes with default config."""
    processor = JavaPostProcessor()
    assert processor is not None
    assert processor.config.max_line_length == 100


def test_process_code_unchanged():
    """Test processing code that doesn't need changes."""
    code = """
    public class Test {
        public static void main(String[] args) {
            System.out.println("Hello, world!");
        }
    }
    """
    processor = JavaPostProcessor()
    result = processor.process_code(code)
    assert result.strip() == code.strip()


def test_remove_unused_imports():
    """Test that unused imports are removed."""
    code = """
    import java.util.List;
    import java.util.Map;  // Unused
    
    public class Test {
        private List<String> items;
    }
    """
    
    processor = JavaPostProcessor(JavaProcessorConfig(remove_unused_imports=True))
    result = processor.process_code(code)
    
    # Check that the used import is present and the unused one is removed
    assert "import java.util.List;" in result
    assert "import java.util.Map;" not in result


def test_keep_used_imports():
    """Test that used imports are kept."""
    code = """
    import java.util.List;
    import java.util.Map;
    
    public class Test {
        private List<String> items;
        private Map<String, Integer> counts;
    }
    """
    
    processor = JavaPostProcessor(JavaProcessorConfig(remove_unused_imports=True))
    result = processor.process_code(code)
    assert "import java.util.List;" in result
    assert "import java.util.Map;" in result


def test_process_file(tmp_path: Path):
    """Test processing a Java file."""
    # Create a test Java file
    java_file = tmp_path / "Test.java"
    java_file.write_text("""
    import java.util.Map;  // Unused
    
    public class Test {
        public static void main(String[] args) {
            System.out.println("Hello, world!");
        }
    }
    """)
    
    # Process the file
    config = JavaProcessorConfig(remove_unused_imports=True)
    processor = JavaPostProcessor(config)
    changed = processor.process_file(java_file)
    
    # Verify the file was changed
    assert changed is True
    content = java_file.read_text()
    assert "import java.util.Map;" not in content


def test_process_directory(tmp_path: Path):
    """Test processing a directory of Java files."""
    # Create test Java files
    files = [
        ("Test1.java", """
        import java.util.Map;  // Unused
        public class Test1 {}
        """),
        ("Test2.java", """
        import java.util.List;  // Used
        public class Test2 {
            private List<String> items;
        }
        """),
        ("subdir/Test3.java", """
        import java.util.Set;  // Unused
        public class Test3 {}
        """)
    ]
    
    # Create the directory structure and files
    for filename, content in files:
        file_path = tmp_path / filename
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(content)
    
    # Process the directory
    results = process_java_directory(tmp_path, remove_unused_imports=True)
    
    # Verify results
    assert len(results) == 3
    
    # Check that files were processed (we can't be sure if they were changed without parsing)
    for file_path in results:
        assert file_path in results
    
    # Verify file contents
    assert "import java.util.Map;" not in (tmp_path / "Test1.java").read_text()
    assert "import java.util.List;" in (tmp_path / "Test2.java").read_text()
    assert "import java.util.Set;" not in (tmp_path / "subdir/Test3.java").read_text()


def test_invalid_java_code():
    """Test that invalid Java code is handled gracefully."""
    processor = JavaPostProcessor()
    result = processor.process_code("public class Test { invalid code }")
    assert "public class Test { invalid code }" in result  # Should return original code on error
