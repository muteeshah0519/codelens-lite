"""Unit tests for SmellDetector and reversible RefactoringCommand classes."""

from pathlib import Path
from codelens.analyzer.smells import SmellDetector
from codelens.models import ClassInfo, MethodInfo, ModuleInfo, ProjectModel
from codelens.refactor.commands import ExtractMethodCommand, RenameSymbolCommand


def test_smell_detector_flags_long_method_and_god_class() -> None:
    """Verify LongMethod, HighComplexity, LongParameterList, and GodClass detection."""
    bad_method = MethodInfo(
        name="process_all",
        lineno=10,
        end_lineno=40,
        loc=31,
        complexity=10,
        parameters=["a", "b", "c", "d", "e"],
    )
    god_cls = ClassInfo(
        name="MegaManager", lineno=1, end_lineno=200, loc=200, methods=[bad_method]
    )
    project = ProjectModel(
        repo_name="demo",
        root_path=".",
        modules=[ModuleInfo(path="core.py", loc=200, classes=[god_cls])],
    )
    findings = SmellDetector().analyze(project)
    rules = {f.rule for f in findings}
    assert {"GodClass", "LongMethod", "HighComplexity", "LongParameterList"}.issubset(
        rules
    )


def test_rename_symbol_execute_and_undo(tmp_path: Path) -> None:
    """Verify RenameSymbolCommand renames identifiers and restores cleanly on undo()."""
    target = tmp_path / "calc.py"
    original = "def old_calc(x):\n    return old_calc_helper(x)\n"
    target.write_text(original, encoding="utf-8")

    cmd = RenameSymbolCommand(target, "old_calc", "new_calc")
    cmd.execute()
    assert "def new_calc(x):" in target.read_text(encoding="utf-8")
    assert "old_calc_helper" in target.read_text(encoding="utf-8")

    cmd.undo()
    assert target.read_text(encoding="utf-8") == original


def test_extract_method_execute_and_undo(tmp_path: Path) -> None:
    """Verify ExtractMethodCommand extracts lines into a helper and rolls back on undo()."""
    target = tmp_path / "flow.py"
    original = "def run():\n    x = 1\n    y = 2\n    return x + y\n"
    target.write_text(original, encoding="utf-8")

    cmd = ExtractMethodCommand(
        target, start_line=2, end_line=3, helper_name="init_vars"
    )
    cmd.execute()
    updated = target.read_text(encoding="utf-8")
    assert "def init_vars():" in updated
    assert "    init_vars()" in updated

    cmd.undo()
    assert target.read_text(encoding="utf-8") == original
