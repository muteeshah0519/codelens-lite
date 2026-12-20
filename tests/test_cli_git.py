"""Unit tests for RepoManager, ReportGenerator, and CLI commands."""

from pathlib import Path
from git import Repo
from codelens.cli.main import main
from codelens.git_ops.repo_manager import RepoManager
from codelens.models import Finding, ModuleInfo, ProjectModel
from codelens.report.html_report import ReportGenerator


def test_repo_manager_clone_and_branches(tmp_path: Path) -> None:
    """Verify cloning a local Git repo and listing its branches."""
    src_repo = tmp_path / "sample_src"
    src_repo.mkdir()
    repo = Repo.init(src_repo)
    sample_file = src_repo / "app.py"
    sample_file.write_text("print('hello')\n", encoding="utf-8")
    repo.index.add(["app.py"])
    repo.index.commit("Initial commit")

    manager = RepoManager(workspace_dir=str(tmp_path / "ws"))
    cloned = manager.clone_repo(str(src_repo))
    assert cloned.exists()
    assert len(manager.list_branches(cloned)) >= 1


def test_report_exports_json_and_html(tmp_path: Path) -> None:
    """Verify JSON and HTML report files are generated with findings."""
    project = ProjectModel(
        repo_name="demo",
        root_path=str(tmp_path),
        modules=[ModuleInfo(path="main.py", loc=25)],
        findings=[
            Finding(
                rule="LongMethod",
                severity="warning",
                file_path="main.py",
                lineno=10,
                message="Function exceeds 20 lines",
                suggestion="Extract helper method",
            )
        ],
    )
    reporter = ReportGenerator()
    json_file = reporter.export_json(project, tmp_path / "out" / "report.json")
    html_file = reporter.export_html(project, tmp_path / "out" / "report.html")
    assert "LongMethod" in json_file.read_text(encoding="utf-8")
    assert "CodeLens Lite Report: demo" in html_file.read_text(encoding="utf-8")


def test_cli_analyze_command(tmp_path: Path) -> None:
    """Verify the CLI analyze command runs cleanly on a directory."""
    (tmp_path / "hello.py").write_text("x = 1\ny = 2\n", encoding="utf-8")
    out_dir = tmp_path / "reports"
    exit_code = main(["analyze", str(tmp_path), "--out", str(out_dir)])
    assert exit_code == 0
    assert (out_dir / "report.html").exists()
