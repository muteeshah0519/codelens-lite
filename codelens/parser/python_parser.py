"""AST-based Python source parser producing ProjectModel metrics."""

import ast
from pathlib import Path
from codelens.models import ClassInfo, MethodInfo, ModuleInfo, ProjectModel


class PythonParser:
    """Parses Python files or directories into a structured ProjectModel."""

    def parse_project(self, root_path: str | Path) -> ProjectModel:
        """Recursively parse all .py files under root_path into a ProjectModel."""
        root = Path(root_path)
        modules: list[ModuleInfo] = []
        py_files = [root] if root.is_file() else sorted(root.rglob("*.py"))

        for py_file in py_files:
            if any(
                part.startswith(".") or part == "__pycache__" for part in py_file.parts
            ):
                continue
            modules.append(
                self.parse_file(
                    py_file, base_dir=root if root.is_dir() else root.parent
                )
            )

        return ProjectModel(
            repo_name=root.resolve().name,
            root_path=str(root),
            modules=modules,
        )

    def parse_file(
        self, file_path: str | Path, base_dir: Path | None = None
    ) -> ModuleInfo:
        """Parse a single Python file and extract module, class, and method metadata."""
        path = Path(file_path)
        source = path.read_text(encoding="utf-8")
        tree = ast.parse(source, filename=str(path))
        rel_path = str(path.relative_to(base_dir)) if base_dir else path.name

        classes: list[ClassInfo] = []
        functions: list[MethodInfo] = []

        for node in tree.body:
            if isinstance(node, ast.ClassDef):
                classes.append(self._extract_class(node))
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                functions.append(self._extract_method(node))

        return ModuleInfo(
            path=rel_path.replace("\\", "/"),
            loc=len(source.splitlines()),
            classes=classes,
            functions=functions,
        )

    def _extract_class(self, node: ast.ClassDef) -> ClassInfo:
        end_lineno = getattr(node, "end_lineno", node.lineno) or node.lineno
        bases = [ast.unparse(base) for base in node.bases]
        methods = [
            self._extract_method(item)
            for item in node.body
            if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef))
        ]
        return ClassInfo(
            name=node.name,
            lineno=node.lineno,
            end_lineno=end_lineno,
            loc=end_lineno - node.lineno + 1,
            bases=bases,
            methods=methods,
        )

    def _extract_method(
        self, node: ast.FunctionDef | ast.AsyncFunctionDef
    ) -> MethodInfo:
        end_lineno = getattr(node, "end_lineno", node.lineno) or node.lineno
        params = [arg.arg for arg in node.args.args if arg.arg != "self"]
        complexity = 1 + sum(
            1
            for child in ast.walk(node)
            if isinstance(
                child,
                (
                    ast.If,
                    ast.For,
                    ast.AsyncFor,
                    ast.While,
                    ast.ExceptHandler,
                    ast.With,
                    ast.IfExp,
                ),
            )
        )
        return MethodInfo(
            name=node.name,
            lineno=node.lineno,
            end_lineno=end_lineno,
            loc=end_lineno - node.lineno + 1,
            complexity=complexity,
            parameters=params,
        )
