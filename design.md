Technical Design: COBOL to Java Translator
1. System Architecture
The translation tool is designed as a modular, agent-based system. Each agent is a self-contained unit with a specific role, inputs, and outputs. A central Orchestrator manages the workflow, passing data between agents in a Directed Acyclic Graph (DAG) pattern. This design allows for parallel processing, checkpointing, and easy component replacement.

+--------------------+      +--------------------+      +--------------------+
| Project Ingestion  | ---> |   Parser Agent     | ---> | Dependency Graph   |
| (Source Files)     |      |  (COBOL ASTs)      |      |  (Call Graph)      |
+--------------------+      +--------------------+      +--------------------+
          |                            |                            |
          |                            |                            |
          V                            V                            V
+-------------------------------------------------------------------------+
|                    Orchestrator & Workflow Engine                       |
+-------------------------------------------------------------------------+
          |
          V
+--------------------+      +--------------------+      +--------------------+
|  Chunking Agent    | ---> |  Translator Agent  | ---> | Post-processing &  |
|  (Translation Tasks)|      |  (Java Snippets)   |      |  Reassembly        |
+--------------------+      +--------------------+      +--------------------+
                                     |                            |
                                     V                            V
                                +--------------------+
                                |  Verification &    |
                                |  Testing Agent     |
                                |  (Test Reports)    |
                                +--------------------+
                                     |
                                     V
                                +--------------------+
                                | Human-in-Loop UI   |
                                +--------------------+

2. Agent Specifications
2.1 Project Ingestion Agent
Input: workspace_root (string), config (dict).

Output: ProjectSnapshot (JSON object).

Data Structure:

{
  "snapshot_id": "string",
  "files": [
    {
      "path": "string",
      "hash": "string",
      "type": "program" | "copybook" | "jcl",
      "encoding": "string"
    }
  ]
}

Logic: A recursive file walker with include/exclude rules. Detects file types based on extension. Computes SHA256 hash for each file's content to enable incremental updates.

2.2 Parser Agent
Input: A single COBOL source file (from ProjectSnapshot).

Output: A parse tree or AST (JSON object), a symbol table (JSON object).

Data Structure: A structured representation of the COBOL code as a tree, with each node containing type, value, and position metadata. The symbol table maps identifiers to their scope and type.

Logic: Utilizes a production COBOL parser (e.g., tree-sitter bindings) to generate a full AST. Preserves all original whitespace and comments.

2.3 Dependency & Graph Builder Agent
Input: An array of ASTs and symbol tables.

Output: CallGraph (JSON object), DataAccessGraph (JSON object).

Data Structure: A directed graph representation where nodes are program names and edges represent CALL or PERFORM relationships.

Logic: Traverses the ASTs to identify control flow keywords (CALL, PERFORM). Resolves program names to build a directed graph. Detects and flags circular dependencies for special handling.

2.4 Semantic Extractor / Data Mapper Agent
Input: ASTs, copybook files, external schemas.

Output: DataModels (JSON object).

Data Structure: A JSON representation of data classes (POJOs) with fields, types, and annotations.

Logic: Parses DATA DIVISION and PIC clauses. Maps COBOL data types (e.g., PIC 9(5)V99) to Java types (BigDecimal or double). Identifies arrays (OCCURS) and maps them to Java collections.

2.5 Chunking & Context Agent
Input: ASTs, CallGraph, DataModels.

Output: An array of TranslationTask objects.

Data Structure:

{
  "chunk_id": "string",
  "source_code": "string",
  "context": {
    "summary": "string",
    "copybooks": ["string"],
    "data_models": ["string"]
  }
}

Logic: Breaks down large programs into smaller, semantically meaningful units (e.g., a SECTION or a PARAGRAPH). For each chunk, it retrieves and attaches relevant context (copybook code, summaries of called programs) from the data store to avoid information loss during translation.

2.6 Translator Agent (Hybrid Engine)
Input: A single TranslationTask.

Output: TranslationResult (JSON object).

Data Structure:

{
  "status": "success" | "retry" | "fail",
  "java_code": "string",
  "confidence_score": 0.0,
  "tokens_used": 0,
  "log": ["string"]
}

Logic: A pipeline with three stages: (1) Rule Engine for direct, deterministic translations (e.g., COPY statements). (2) Template Engine for common patterns. (3) LLM Call for complex logic, using a structured prompt with RAG for context. Auto-retries with an error-correcting prompt if the initial attempt fails to compile.

2.7 Post-processing & Reassembly Agent
Input: Array of TranslationResult objects.

Output: A complete, formatted Java project.

Data Structure: A directory structure containing .java files, pom.xml or build.gradle build scripts, and CI/CD configuration.

Logic: Merges Java snippets from the Translator Agent. Uses an AST-based rewriter to perform cross-chunk refactoring (e.g., consistent naming conventions, import resolution). Runs a Java code formatter.

2.8 Test & Verification Agent
Input: Translated Java code, original COBOL tests or sample data.

Output: TestReport (JSON object).

Data Structure: A report detailing compilation status, unit test results, and a diff report from differential testing.

Logic: Runs javac to check for syntax errors. Translates COBOL test harnesses to JUnit where possible. For differential testing, it executes both the original COBOL and the translated Java with the same input data and compares the outputs.

2.9 Human-in-Loop Agent (UI)
Input: TestReport and TranslationResult with low confidence.

Output: Human-approved code, manual edits.

Logic: Provides a side-by-side diff view of COBOL and Java code. Allows the user to accept, reject, or edit translated chunks. Captures all human feedback and edits for future fine-tuning of the model and rules.

2.10 Orchestrator & Workflow Engine
Input: A project ID.

Output: A final report and the translated Java project.

Logic: A state machine that manages the flow of data between agents. It's responsible for queueing tasks, handling retries on failure, and providing a unified log of the entire translation process.