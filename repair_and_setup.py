# repair_and_setup.py
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
BUILD_DIR = PROJECT_ROOT / "build"
BUILD_DIR.mkdir(exist_ok=True)
LIB_PATH = str(BUILD_DIR / "languages.so")

def run(cmd: list[str]):
    """Helper function to run shell commands."""
    try:
        print(f"Running command: {' '.join(cmd)}")
        subprocess.run(cmd, check=True, capture_output=True, text=True)
    except subprocess.CalledProcessError as e:
        print(f"Error executing command: {e}")
        print(f"Stdout: {e.stdout}")
        print(f"Stderr: {e.stderr}")
        sys.exit(1)
    except FileNotFoundError:
        print(f"Error: Command not found. Please ensure that '{cmd[0]}' is in your PATH.")
        sys.exit(1)

def main():
    """Main function to perform the repair and setup."""
    print("Starting repair and setup process for tree-sitter-cobol...")

    # Step 1: Uninstall existing tree-sitter packages
    print("Uninstalling existing 'tree-sitter' packages...")
    run([sys.executable, "-m", "pip", "uninstall", "-y", "tree-sitter"])
    print("Uninstallation complete.")

    # Step 2: Reinstall the correct tree-sitter package
    print("Reinstalling 'tree-sitter'...")
    run([sys.executable, "-m", "pip", "install", "--upgrade", "tree-sitter"])
    print("Reinstallation complete.")

    # Step 3: Ensure the tree-sitter-cobol grammar is cloned
    cobol_repo = "https://github.com/connorlay/tree-sitter-cobol"
    cobol_dir = BUILD_DIR / "tree-sitter-cobol"
    if not cobol_dir.exists():
        print(f"Cloning {cobol_repo}...")
        run(["git", "clone", "--depth", "1", cobol_repo, str(cobol_dir)])
        print("Cloning complete.")
    else:
        print("tree-sitter-cobol repository already exists. Skipping cloning.")

    # Step 4: Build the language library
    from tree_sitter import Language

    print(f"Building tree-sitter-cobol to {LIB_PATH}...")
    try:
        Language.build_library(
            LIB_PATH,
            [str(cobol_dir)]
        )
        print("Done!")
    except Exception as e:
        print(f"Error building language library: {e}")
        print("Please ensure you have a C compiler (like Visual Studio Build Tools) installed.")
        sys.exit(1)

if __name__ == "__main__":
    main()
