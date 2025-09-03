"""Test COBOL to Java translation on sample files."""
import asyncio
import json
import pytest
from pathlib import Path
from typing import Dict, Any

from janus.agents.confidence import ConfidenceScorer, ConfidenceLevel
from janus.agents.hybrid_translator import HybridTranslator  # Corrected import
from janus.orchestrator.contracts import TranslationTask, TranslationStatus

# Sample files to test
SAMPLE_FILES = [
    "samples/cobol/HELLOW.cob",
    "samples/cobol/PAYROLL.cob"
]

@pytest.mark.parametrize("file_path", SAMPLE_FILES)
@pytest.mark.asyncio
async def test_translation(file_path: str) -> None:
    """Test translation of a single COBOL file."""
    path = Path(file_path)
    if not path.exists():
        pytest.skip(f"File not found: {file_path}")

    # Read the COBOL source
    cobol_code = path.read_text(encoding='utf-8')

    # Prepare translation task
    task = TranslationTask(
        source_path=str(path.absolute()),
        source_code=cobol_code,
        context={
            "program_name": path.stem,
            "source_file": str(path)
        }
    )
    
    # Initialize the translator
    translator = HybridTranslator()
    
    # Print initial debug info
    print("\n" + "="*80)
    print(f"TRANSLATING: {file_path}")
    print("-"*80)
    print(f"File size: {len(cobol_code)} characters")

    print("\nStarting translation...")
    result = await translator.translate(task)
    
    # Print translation results
    print("\nTRANSLATION RESULTS:")
    print("-"*80)
    print(f"Status: {'SUCCESS' if result.status == TranslationStatus.success else 'FAILED'}")
    print(f"Translation confidence: {result.confidence_score:.2f}")
    
    if hasattr(result, 'tokens_used'):
        print(f"Tokens used: {result.tokens_used}")

    print(f"Generated Java code length: {len(result.java_code) if result.java_code else 0} characters")

    # Assert that translation was successful
    assert result is not None, f"Translation result is None for {file_path}"
    assert result.status == TranslationStatus.success, f"Translation failed with status {result.status} for {file_path}"
    assert result.java_code is not None and len(result.java_code) > 0, f"No Java code generated for {file_path}"
    
    # Save the result for inspection
    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)
    
    output_file = output_dir / f"{path.stem}_java.java"
    output_file.write_text(result.java_code, encoding='utf-8')
    print(f"Java code saved to {output_file.absolute()}")