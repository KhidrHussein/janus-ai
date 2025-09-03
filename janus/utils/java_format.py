from __future__ import annotations

import shutil
import subprocess
from pathlib import Path


def format_java_file(java_file: Path) -> None:
    """Format a Java file with google-java-format if available on PATH.

    This is best-effort; silently returns if the formatter is not installed.
    """
    exe = shutil.which("google-java-format")
    if not exe:
        return
    subprocess.run([exe, "-i", str(java_file)], check=False)
