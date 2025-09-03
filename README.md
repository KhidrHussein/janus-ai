# Janus AI

COBOL → Java codebase translator (MVP scaffold).

## Quickstart

Requirements: Python 3.11+

### Install
```
python -m pip install -e .
```

### CLI
```
janus --help
janus ingest samples/cobol
janus parse samples/cobol/HELLOW.cob
```

Artifacts are written to `output/`.

## Roadmap (v0.1)
- Ingestion agent (scan/hash/classify)
- Parser (stub → tree-sitter-cobol)
- Minimal rule-based translator (skeletons)
- Post-processing (formatter, merge)
- Verification (javac compile)
