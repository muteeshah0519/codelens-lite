# CodeLens Lite

A lightweight command-line static analyzer, PlantUML class diagram generator, and refactoring advisor for Python 3.10+ repositories. Built for the **Software Construction & Design (SCD)** semester project at NUML (BSSE 5-A, Instructor: Ms. Saiqa Anjum).

## Features
- **Git Operations (`codelens.git_ops.repo_manager`):** Clone GitHub repositories (with optional `--branch`), pull updates, and list local/remote branches with clean error handling.
- **AST Parsing (`codelens.parser.python_parser`):** Recursively parse `.py` files into a `ProjectModel` (`ModuleInfo`, `ClassInfo`, `MethodInfo`) capturing LOC, base classes, method parameters, and cyclomatic complexity.
- **Class Diagram Recovery (`codelens.uml.plantuml_gen`):** Generate PlantUML `@startuml ... @enduml` class diagrams with methods, parameters, and inheritance (`<|--`).
- **Code Smell Detection (`codelens.analyzer.smells`):** Detect `LongMethod`, `HighComplexity`, `LongParameterList`, and `GodClass` findings with actionable suggestions.
- **Automated Refactoring (`codelens.refactor.commands`):** Command-pattern `RenameSymbolCommand` and `ExtractMethodCommand` with `undo()` rollback and CLI before/after metric reporting.
- **JSON & HTML Reporting (`codelens.report.html_report`):** Export `report.json` and a self-contained `report.html` summarizing smells, per-module metrics, and generated diagram links.

## Installation
```bash
git clone [https://github.com/muteeshah0519/codelens-lite.git](https://github.com/muteeshah0519/codelens-lite.git)
cd codelens-lite
pip install -e .
```

## CLI Usage
```bash
# Clone, pull, or list branches
codelens clone [https://github.com/muteeshah0519/codelens-lite](https://github.com/muteeshah0519/codelens-lite) --branch main
codelens pull workspace/codelens-lite
codelens branches workspace/codelens-lite

# Analyze a local directory or GitHub URL (default output folder: output/)
codelens analyze . --out output
codelens analyze [https://github.com/muteeshah0519/codelens-lite](https://github.com/muteeshah0519/codelens-lite) --out output

# Apply automated refactorings with before/after LOC and finding counts
codelens rename path/to/file.py old_name new_name
codelens extract path/to/file.py 12 24 helper_func
```

Each `analyze` run writes:
- `output/class_diagram.puml`
- `output/report.json`
- `output/report.html`

## Current Smell Detection Rules
| Smell Rule | Current Threshold | Severity | Suggestion |
| :--- | :--- | :--- | :--- |
| `LongMethod` | > 20 LOC | `warning` | Extract smaller helper functions |
| `HighComplexity` | Cyclomatic complexity > 8 | `high` | Simplify nested conditionals or use guard clauses |
| `LongParameterList` | > 4 parameters (excluding `self`) | `warning` | Group related parameters into a dataclass |
| `GodClass` | > 10 methods or > 150 LOC | `high` | Split responsibilities into smaller cohesive classes |

## Architecture & Module Layout
CodeLens Lite uses a layered package layout keeping helper classes consolidated:
- `codelens/models.py` — Shared dataclasses (`ProjectModel`, `ModuleInfo`, `ClassInfo`, `MethodInfo`, `Finding`).
- `codelens/git_ops/repo_manager.py` — `RepoManager` wrapper around GitPython.
- `codelens/parser/python_parser.py` — `PythonParser` AST analyzer.
- `codelens/analyzer/smells.py` — `SmellDetector` rule checks.
- `codelens/uml/plantuml_gen.py` — `PlantUMLGenerator` class diagram renderer.
- `codelens/refactor/commands.py` — `RefactoringCommand`, `RenameSymbolCommand`, and `ExtractMethodCommand`.
- `codelens/report/html_report.py` — `ReportGenerator` JSON/HTML exporter.
- `codelens/cli/main.py` — `codelens` CLI entry point wiring all modules together.

## Screenshots
![CLI Analyze Output](docs/screenshots/cli-analyze.png)
![HTML Summary Report](docs/screenshots/html-report.png)
![Generated PlantUML Class Diagram](docs/screenshots/class-diagram.png)

## Quality Checks
```bash
python -m black --check codelens tests
python -m pylint codelens --fail-under=8.0
python -m pytest --cov=codelens/parser --cov=codelens/analyzer --cov=codelens/refactor --cov-report=term-missing --cov-fail-under=70
```

## Team & Roles
| Member | Roll No. | GitHub | Primary Modules |
| :--- | :--- | :--- | :--- |
| Muhammad Mutee Ur Rehman Shah (Lead) | R-SE9244829 | `@muteeshah0519` | `git_ops`, `cli`, `report`, `models`, CI workflow |
| Areesh Amir | R-SE9244831 | `@aun57672-tech` | `analyzer`, `refactor` |
| Syeda Maryum Shah | R-SE9244812 | `@Maryum-shah` | `parser`, `uml` |

*Note: Compared to the project brief's default Member B/C labels, Areesh Amir (`analyzer`/`refactor`) and Syeda Maryum Shah (`parser`/`uml`) swapped labels while preserving full module ownership.*

## Acknowledgements
Built with Python 3.10+ (`ast`, `dataclasses`, `argparse`), GitPython, PlantUML, Pytest / `pytest-cov`, Pylint, Black, and GitHub Actions.