"""Reversible refactoring commands implementing the Command pattern."""

import re
from abc import ABC, abstractmethod
from pathlib import Path


class RefactoringCommand(ABC):
    """Abstract base command supporting execute() and undo() rollback."""

    def __init__(self, file_path: str | Path) -> None:
        self.file_path = Path(file_path)
        self._backup_content: str | None = None

    def _snapshot(self) -> str:
        content = self.file_path.read_text(encoding="utf-8")
        if self._backup_content is None:
            self._backup_content = content
        return content

    @abstractmethod
    def execute(self) -> None:
        """Apply the refactoring transformation to disk."""

    def undo(self) -> None:
        """Restore the original file content prior to execute()."""
        if self._backup_content is not None:
            self.file_path.write_text(self._backup_content, encoding="utf-8")


class RenameSymbolCommand(RefactoringCommand):
    """Safely renames a whole-word identifier across a Python file."""

    def __init__(self, file_path: str | Path, old_name: str, new_name: str) -> None:
        super().__init__(file_path)
        self.old_name = old_name
        self.new_name = new_name

    def execute(self) -> None:
        content = self._snapshot()
        updated = re.sub(rf"\b{re.escape(self.old_name)}\b", self.new_name, content)
        self.file_path.write_text(updated, encoding="utf-8")


class ExtractMethodCommand(RefactoringCommand):
    """Extracts a contiguous range of lines into a new helper function."""

    def __init__(
        self, file_path: str | Path, start_line: int, end_line: int, helper_name: str
    ) -> None:
        super().__init__(file_path)
        self.start_line = start_line
        self.end_line = end_line
        self.helper_name = helper_name

    def execute(self) -> None:
        content = self._snapshot()
        lines = content.splitlines()
        extracted = [
            line.lstrip() for line in lines[self.start_line - 1 : self.end_line]
        ]
        indent = len(lines[self.start_line - 1]) - len(
            lines[self.start_line - 1].lstrip()
        )
        helper_block = (
            [f"def {self.helper_name}():"]
            + [f"    {line}" for line in extracted]
            + [""]
        )
        new_lines = (
            helper_block
            + lines[: self.start_line - 1]
            + [f"{' ' * indent}{self.helper_name}()"]
            + lines[self.end_line :]
        )
        self.file_path.write_text("\n".join(new_lines) + "\n", encoding="utf-8")
