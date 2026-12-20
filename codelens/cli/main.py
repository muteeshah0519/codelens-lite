"""Command-line interface for CodeLens Lite."""

import argparse
from pathlib import Path
from codelens.git_ops.repo_manager import RepoManager
from codelens.models import ProjectModel, ModuleInfo
from codelens.report.html_report import ReportGenerator


def build_parser() -> argparse.ArgumentParser:
    """Configure CLI subcommands for cloning, analyzing, and reporting."""
    parser = argparse.ArgumentParser(
        prog="codelens", description="GitHub Repository Analyzer & Refactoring Advisor"
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    clone_cmd = subparsers.add_parser("clone", help="Clone a GitHub repository")
    clone_cmd.add_argument("url", help="Repository URL")
    clone_cmd.add_argument("--branch", default=None, help="Optional branch name")

    analyze_cmd = subparsers.add_parser("analyze", help="Analyze a local directory")
    analyze_cmd.add_argument("path", help="Path to local repository")
    analyze_cmd.add_argument("--out", default="output", help="Report output directory")
    return parser


def scan_basic_modules(root: Path) -> ProjectModel:
    """Collect Python file line counts into a ProjectModel."""
    modules = []
    for py_file in sorted(root.rglob("*.py")):
        if ".venv" in py_file.parts or "__pycache__" in py_file.parts:
            continue
        lines = py_file.read_text(encoding="utf-8", errors="ignore").splitlines()
        modules.append(ModuleInfo(path=str(py_file.relative_to(root)), loc=len(lines)))
    return ProjectModel(repo_name=root.name, root_path=str(root), modules=modules)


def main(argv: list[str] | None = None) -> int:
    """Execute the parsed CLI command."""
    args = build_parser().parse_args(argv)
    if args.command == "clone":
        manager = RepoManager()
        dest = manager.clone_repo(args.url, branch=args.branch)
        print(f"Repository ready at: {dest}")
        return 0

    if args.command == "analyze":
        target = Path(args.path).resolve()
        project = scan_basic_modules(target)
        reporter = ReportGenerator()
        out_dir = Path(args.out)
        reporter.export_json(project, out_dir / "report.json")
        reporter.export_html(project, out_dir / "report.html")
        print(f"Analyzed {len(project.modules)} files ({project.total_loc} LOC).")
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
