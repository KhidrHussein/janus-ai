from __future__ import annotations

import json
import subprocess
from pathlib import Path
import typer
from rich.console import Console
from rich.table import Table

from .orchestrator.contracts import ProjectSnapshot
from .agents.ingestion import ingest_project
from .agents.parser_cobol import parse_file
from .agents.translator_rule import rule_based_translate
from .agents.dependency_graph import DependencyGraph

app = typer.Typer(add_completion=False, help="Janus AI CLI")
console = Console()


@app.command()
def ingest(
    workspace: Path = typer.Argument(..., exists=True, file_okay=False, dir_okay=True, readable=True),
    include: str = typer.Option("*,**/*", help="Comma-separated glob include patterns"),
    exclude: str = typer.Option("", help="Comma-separated glob patterns to exclude"),
    out: Path = typer.Option(Path("output/snapshots"), help="Output directory for snapshot JSON"),
):
    """Scan workspace and produce a ProjectSnapshot JSON."""
    includes = [p.strip() for p in include.split(",") if p.strip()] if include else None
    excludes = [p.strip() for p in exclude.split(",") if p.strip()] if exclude else []
    snapshot = ingest_project(workspace, includes=includes, excludes=excludes)
    out.mkdir(parents=True, exist_ok=True)
    out_file = out / f"snapshot_{snapshot.snapshot_id}.json"
    out_file.write_text(snapshot.model_dump_json(indent=2))
    console.print(f"[green]Snapshot written:[/green] {out_file}")

    table = Table(title="Project Files")
    table.add_column("Type")
    table.add_column("Count", justify="right")
    types = {}
    for f in snapshot.files:
        types[f.type] = types.get(f.type, 0) + 1
    for t, c in sorted(types.items()):
        table.add_row(t, str(c))
    console.print(table)


@app.command()
def parse(
    file: Path = typer.Argument(..., exists=True, file_okay=True, dir_okay=False, readable=True),
    out: Path = typer.Option(Path("output/ast"), help="Output directory for AST and symbols"),
):
    """Parse a COBOL file and emit AST + symbol table JSON."""
    try:
        out.mkdir(parents=True, exist_ok=True)
        result = parse_file(file)
        
        if result.ast.get('type') == 'Error':
            console.print(f"[red]Error parsing {file}:[/red] {result.ast.get('error')}")
            raise typer.Exit(1)
            
        ast_path = out / (file.stem + ".ast.json")
        sym_path = out / (file.stem + ".symbols.json")
        
        ast_path.write_text(json.dumps(result.ast, indent=2))
        sym_path.write_text(json.dumps(result.symbols, indent=2))
        
        console.print(f"[green]✓ Successfully parsed {file.name}[/green]")
        console.print(f"  AST:      {ast_path}")
        console.print(f"  Symbols:  {sym_path}")
        
    except Exception as e:
        console.print(f"[red]Error:[/red] Failed to parse {file}")
        console.print(f"  {str(e)}")
        if 'ast' in locals() and hasattr(result, 'ast') and 'error' in result.ast:
            console.print(f"  Details: {result.ast['error']}")
        raise typer.Exit(1)


@app.command()
def analyze(
    workspace: Path = typer.Argument(..., exists=True, file_okay=False, dir_okay=True, readable=True),
    include: str = typer.Option("**/*.cob,**/*.cbl", help="Comma-separated glob patterns for COBOL files"),
    out: Path = typer.Option(Path("output/dependency_graph.json"), help="Output file for dependency graph"),
):
    """Analyze dependencies between COBOL programs and generate a dependency graph."""
    from .agents.parser_cobol import parse_file
    from .agents.ingestion import ingest_project
    
    # Ingest project files
    includes = [p.strip() for p in include.split(",") if p.strip()] if include else None
    snapshot = ingest_project(workspace, includes=includes)
    
    # Initialize dependency graph
    graph = DependencyGraph()
    
    # Parse each COBOL file and add to graph
    console.print("[blue]Analyzing COBOL programs...[/blue]")
    for file in snapshot.files:
        if file.type == "program":
            try:
                # Parse the COBOL file
                result = parse_file(workspace / file.path)
                if result:
                    # Add to dependency graph
                    graph.add_program(result, file.type)
                    console.print(f"  ✓ Parsed: {file.path}")
            except Exception as e:
                console.print(f"  ✗ Error parsing {file.path}: {e}", style="red")
    
    # Find circular dependencies
    cycles = graph.find_circular_dependencies()
    
    # Print summary
    console.print("\n[green]Dependency Analysis Complete[/green]")
    console.print(f"Programs analyzed: {len(graph.programs)}")
    console.print(f"Copybooks found: {len(graph.copybooks)}")
    
    if cycles:
        console.print("\n[red]Circular Dependencies Found:[/red]")
        for i, cycle in enumerate(cycles, 1):
            console.print(f"  {i}. {' → '.join(cycle)}")
    else:
        console.print("\n[green]No circular dependencies found.[/green]")
    
    # Save the dependency graph
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, 'w') as f:
        import json
        json.dump(graph.to_dict(), f, indent=2)
    console.print(f"\nDependency graph saved to: {out}")


if __name__ == "__main__":
    app()


@app.command()
def translate(
    file: Path = typer.Argument(..., exists=True, file_okay=True, dir_okay=False, readable=True),
    out: Path = typer.Option(Path("output/java"), help="Output directory for Java project"),
):
    """Translate a COBOL file to Java (rule-based MVP)."""
    out.mkdir(parents=True, exist_ok=True)
    result = rule_based_translate(file, out)
    console.print("[green]Translation status:[/green]", result.status.value)
    for line in result.log:
        console.print(" •", line)


@app.command("translate-all")
def translate_all(
    input_dir: Path = typer.Argument(..., exists=True, file_okay=False, dir_okay=True, readable=True),
    include: str = typer.Option("**/*.cob,**/*.cbl", help="Comma-separated glob patterns for COBOL files"),
    out: Path = typer.Option(Path("output/java"), help="Output directory for Java project"),
):
    """Translate all COBOL files under a directory to Java (rule-based MVP)."""
    out.mkdir(parents=True, exist_ok=True)
    patterns = [p.strip() for p in include.split(",") if p.strip()]
    files: list[Path] = []
    for pat in patterns:
        files.extend(input_dir.rglob(pat))
    # De-duplicate while preserving order
    seen = set()
    unique_files = []
    for f in files:
        if f.is_file() and f not in seen:
            seen.add(f)
            unique_files.append(f)
    if not unique_files:
        console.print("[yellow]No COBOL files matched the include patterns.[/yellow]")
        raise typer.Exit(code=0)
    console.print(f"[cyan]Translating {len(unique_files)} file(s)...[/cyan]")
    for f in unique_files:
        res = rule_based_translate(f, out)
        console.print(f"[green]{f} -> {res.status.value}[/green]")


@app.command("run-java")
def run_java(
    project: Path = typer.Option(Path("output/java"), help="Path to generated Java project root"),
    main: str = typer.Option("com.janus.generated.Main", help="Main class to run"),
):
    """Compile and run the generated Java without Gradle (requires JDK on PATH)."""
    src_dir = project / "src" / "main" / "java"
    classes_dir = project / "build" / "classes"
    jar_dir = project / "build" / "libs"
    classes_dir.mkdir(parents=True, exist_ok=True)
    jar_dir.mkdir(parents=True, exist_ok=True)

    # Collect sources
    if not src_dir.exists():
        console.print(f"[red]Source directory not found:[/red] {src_dir}")
        raise typer.Exit(code=1)
    sources = [str(p) for p in src_dir.rglob("*.java")]
    if not sources:
        console.print("[yellow]No Java sources found to compile.[/yellow]")
        raise typer.Exit(code=1)

    console.print("[cyan]Compiling Java sources with javac...[/cyan]")
    try:
        subprocess.run(["javac", "-d", str(classes_dir), *sources], check=True)
    except FileNotFoundError:
        console.print("[red]javac not found on PATH. Install a JDK and try again.[/red]")
        raise typer.Exit(code=1)
    except subprocess.CalledProcessError as e:
        console.print(f"[red]javac failed with exit code {e.returncode}[/red]")
        raise typer.Exit(code=e.returncode or 1)

    jar_path = jar_dir / "janus-generated.jar"
    console.print(f"[cyan]Packaging JAR -> {jar_path}[/cyan]")
    try:
        subprocess.run(["jar", "cfe", str(jar_path), main, "-C", str(classes_dir), "."], check=True)
    except FileNotFoundError:
        console.print("[red]jar tool not found. Ensure JDK bin is on PATH.[/red]")
        raise typer.Exit(code=1)
    except subprocess.CalledProcessError as e:
        console.print(f"[red]jar failed with exit code {e.returncode}[/red]")
        raise typer.Exit(code=e.returncode or 1)

    console.print(f"[green]Running {main} from JAR...[/green]")
    try:
        subprocess.run(["java", "-jar", str(jar_path)], check=True)
    except FileNotFoundError:
        console.print("[red]java not found on PATH. Install a JDK and try again.[/red]")
        raise typer.Exit(code=1)
    except subprocess.CalledProcessError as e:
        console.print(f"[red]Program exited with code {e.returncode}[/red]")
        raise typer.Exit(code=e.returncode or 1)
