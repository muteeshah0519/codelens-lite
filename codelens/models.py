"""Core data models representing parsed code elements and smell findings."""

from dataclasses import dataclass, field
from typing import List


@dataclass
class MethodInfo:
    """Metadata and metrics for a single function or method."""

    name: str
    lineno: int
    end_lineno: int
    loc: int
    complexity: int = 1
    parameters: List[str] = field(default_factory=list)


@dataclass
class ClassInfo:
    """Metadata and metrics for a parsed Python class."""

    name: str
    lineno: int
    end_lineno: int
    loc: int
    bases: List[str] = field(default_factory=list)
    attributes: List[str] = field(default_factory=list)
    methods: List[MethodInfo] = field(default_factory=list)


@dataclass
class ModuleInfo:
    """Metadata and metrics for a single Python source file."""

    path: str
    loc: int
    imports: List[str] = field(default_factory=list)
    classes: List[ClassInfo] = field(default_factory=list)
    functions: List[MethodInfo] = field(default_factory=list)
    parse_error: str = ""


@dataclass
class Finding:
    """Represents a detected code smell or quality issue."""

    rule: str
    severity: str
    file_path: str
    lineno: int
    message: str
    suggestion: str


@dataclass
class ProjectModel:
    """Top-level representation of an analyzed repository."""

    repo_name: str
    root_path: str
    modules: List[ModuleInfo] = field(default_factory=list)
    findings: List[Finding] = field(default_factory=list)

    @property
    def total_loc(self) -> int:
        """Return total lines of code across all parsed modules."""
        return sum(m.loc for m in self.modules)
