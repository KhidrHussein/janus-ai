"""Java code formatter using google-java-format if available."""
import subprocess
import shutil
from pathlib import Path
from typing import Optional

def format_java_file(file_path: Path) -> bool:
    """Format a Java source file using google-java-format if available.
    
    Args:
        file_path: Path to the Java source file to format
        
    Returns:
        bool: True if formatting was successful or not needed, False otherwise
    """
    try:
        # Check if google-java-format is installed
        if shutil.which("google-java-format") is None:
            return False
            
        # Format the file in-place
        result = subprocess.run(
            ["google-java-format", "-i", str(file_path)],
            capture_output=True,
            text=True,
            check=False
        )
        
        return result.returncode == 0
        
    except Exception:
        # Silently fail - formatting is optional
        return False
