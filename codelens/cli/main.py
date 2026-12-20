"""Command-line interface for CodeLens Lite."""

import argparse
from pathlib import Path

from codelens.analyzer.smells import SmellDetector
from codelens.git_ops.repo_manager import RepoManager
from codelens.models import ModuleInfo, ProjectModel
from codelens.parser.python_parser import PythonParser
from codelens.refactor.commands import ExtractMethodCommand, RenameSymbolCommand
from codelens.report.html_report import ReportGenerator
from codelens.uml.plantuml_gen import PlantUMLGenerator


def build_parser() -> argparse.ArgumentParser:
    """Configure CLI subcommands for Git, analysis, and refactoring."""
    parser = argparse.ArgumentParser(
        prog="codelens",
        description="GitHub Repository Analyzer & Refactoring Advisor",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    clone_cmd = subparsers.add_parser("clone", help="Clone a GitHub repository")
    clone_cmd.add_argument("url", help="Repository URL")
    clone_cmd.add_argument("--branch", default=None, help="Optional branch name")

    pull_cmd = subparsers.add_parser("pull", help="Pull updates for a local repo")
    pull_cmd.add_argument("path", help="Path to local repository")

    branches_cmd = subparsers.add_parser(
        "branches", help="List branches of a local repository"
    )
    branches_cmd.add_argument("path", help="Path to local repository")

    analyze_cmd = subparsers.add_parser(
        "analyze", help="Analyze a local directory or GitHub URL"
    )
    analyze_cmd.add_argument("path", help="Local path or GitHub repository URL")
    analyze_cmd.add_argument("--out", default="output", help="Report output directory")

    rename_cmd = subparsers.add_parser(
        "rename", help="Rename a symbol inside a Python file"
    )
    rename_cmd.add_argument("file", help="Target Python file path")
    rename_cmd.add_argument("old_name", help="Existing identifier name")
    rename_cmd.add_argument("new_name", help="Replacement identifier name")

    extract_cmd = subparsers.add_parser(
        "extract", help="Extract a line range into a helper function"
    )
    extract_cmd.add_argument("file", help="Target Python file path")
    extract_cmd.add_argument("start_line", type=int, help="Start line (1-based)")
    extract_cmd.add_argument("end_line", type=int, help="End line (1-based)")
    extract_cmd.add_argument("helper_name", help="Name for the extracted function")

    return parser


def scan_basic_modules(root: Path) -> ProjectModel:
    """Collect Python file line counts into a ProjectModel."""
    modules = []
    for py_file in sorted(root.rglob("*.py")):
        if ".venv" in py_file.parts or "__pycache__" in py_file.parts:
            continue
        lines = py_file.read_text(encoding="utf-8", errors="ignore").splitlines()
        modules.append(ModuleInfo(path=str(py_file.relative_to(root)), loc=len(lines)))
    return ProjectModel(
        repo_name=root.resolve().name,
        root_path=str(root),
        modules=modules,
    )


def _is_remote_url(target: str) -> bool:
    """Return True when target looks like a Git remote URL."""
    return target.startswith(("http://", "https://", "git@"))


def _handle_analyze(args: argparse.Namespace) -> int:
    """Run AST parsing, smell detection, PlantUML export, and reporting."""
    target = (
        RepoManager().clone_repo(args.path)
        if _is_remote_url(args.path)
        else Path(args.path).resolve()
    )
    if not target.exists():
        print(f"Error: target path not found: {target}")
        return 1

    project = PythonParser().parse_project(target)
    findings = SmellDetector().analyze(project)
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    diagram_path = out_dir / "class_diagram.puml"
    diagram_path.write_text(PlantUMLGenerator().generate(project), encoding="utf-8")

    reporter = ReportGenerator()
    json_path = reporter.export_json(project, out_dir / "report.json")
    html_path = reporter.export_html(
        project, out_dir / "report.html", diagram_paths=[diagram_path]
    )

    class_count = sum(len(mod.classes) for mod in project.modules)
    print(
        f"Analyzed {len(project.modules)} files "
        f"({project.total_loc} LOC, {class_count} classes, {len(findings)} findings)."
    )
    print(f"Diagram: {diagram_path}")
    print(f"JSON:    {json_path}")
    print(f"HTML:    {html_path}")
    return 0


def _handle_refactor(args: argparse.Namespace) -> int:
    """Execute a refactoring command and display before/after metrics."""
    file_path = Path(args.file).resolve()
    if not file_path.exists():
        print(f"Error: file not found: {file_path}")
        return 1
    if args.command == "extract" and (
        args.start_line < 1 or args.end_line < args.start_line
    ):
        print("Error: start_line must be >= 1 and end_line >= start_line.")
        return 1

    parser = PythonParser()
    detector = SmellDetector()
    before_mod = parser.parse_file(file_path, base_dir=file_path.parent)
    before_findings = len(
        detector.analyze(
            ProjectModel(
                repo_name=file_path.parent.name,
                root_path=str(file_path.parent),
                modules=[before_mod],
            )
        )
    )

    if args.command == "rename":
        RenameSymbolCommand(file_path, args.old_name, args.new_name).execute()
        label = f"Renamed '{args.old_name}' -> '{args.new_name}'"
    else:
        ExtractMethodCommand(
            file_path, args.start_line, args.end_line, args.helper_name
        ).execute()
        label = (
            f"Extracted lines {args.start_line}-{args.end_line} "
            f"into '{args.helper_name}()'"
        )

    after_mod = parser.parse_file(file_path, base_dir=file_path.parent)
    after_findings = len(
        detector.analyze(
            ProjectModel(
                repo_name=file_path.parent.name,
                root_path=str(file_path.parent),
                modules=[after_mod],
            )
        )
    )
    print(f"{label} in {file_path.name}.")
    print(
        f"Metrics: LOC {before_mod.loc} -> {after_mod.loc} | "
        f"Findings {before_findings} -> {after_findings}"
    )
    return 0


def _handle_git(args: argparse.Namespace) -> int:
    """Execute Git clone, pull, or branch listing commands."""
    manager = RepoManager()
    if args.command == "clone":
        dest = manager.clone_repo(args.url, branch=args.branch)
        print(f"Repository ready at: {dest}")
        return 0
    if args.command == "pull":
        dest = manager.pull_repo(args.path)
        print(f"Updated repository at: {dest}")
        return 0
    branches = manager.list_branches(args.path)
    print("Branches:" if branches else "No branches found.")
    for name in branches:
        print(f"  - {name}")
    return 0


def main(argv: list[str] | None = None) -> int:
    """Execute the parsed CLI command."""
    args = build_parser().parse_args(argv)
    try:
        if args.command in {"clone", "pull", "branches"}:
            return _handle_git(args)
        if args.command == "analyze":
            return _handle_analyze(args)
        if args.command in {"rename", "extract"}:
            return _handle_refactor(args)
    except (IndexError, OSError, RuntimeError, SyntaxError, UnicodeDecodeError) as exc:
        print(f"Error: {exc}")
        return 1
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
