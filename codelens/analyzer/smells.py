"""Rule-based code smell detector operating on ProjectModel metrics."""

from codelens.models import Finding, MethodInfo, ProjectModel


class SmellDetector:
    """Detects LongMethod, GodClass, HighComplexity, and LongParameterList smells."""

    def analyze(self, project: ProjectModel) -> list[Finding]:
        """Scan all modules in a ProjectModel and return detected Finding items."""
        findings: list[Finding] = []
        for module in project.modules:
            for func in module.functions:
                findings.extend(self._check_method(module.path, func))
            for cls in module.classes:
                if len(cls.methods) > 10 or cls.loc > 150:
                    findings.append(
                        Finding(
                            rule="GodClass",
                            severity="high",
                            file_path=module.path,
                            lineno=cls.lineno,
                            message=f"Class '{cls.name}' has {len(cls.methods)} methods ({cls.loc} LOC).",
                            suggestion="Split responsibilities into smaller cohesive classes.",
                        )
                    )
                for method in cls.methods:
                    findings.extend(self._check_method(module.path, method))
        project.findings = findings
        return findings

    def _check_method(self, file_path: str, method: MethodInfo) -> list[Finding]:
        issues: list[Finding] = []
        if method.loc > 20:
            issues.append(
                Finding(
                    rule="LongMethod",
                    severity="warning",
                    file_path=file_path,
                    lineno=method.lineno,
                    message=f"Method '{method.name}' is {method.loc} lines long (> 20).",
                    suggestion="Extract smaller helper functions.",
                )
            )
        if method.complexity > 8:
            issues.append(
                Finding(
                    rule="HighComplexity",
                    severity="high",
                    file_path=file_path,
                    lineno=method.lineno,
                    message=f"Method '{method.name}' has cyclomatic complexity {method.complexity} (> 8).",
                    suggestion="Simplify nested conditionals or use guard clauses.",
                )
            )
        if len(method.parameters) > 4:
            issues.append(
                Finding(
                    rule="LongParameterList",
                    severity="warning",
                    file_path=file_path,
                    lineno=method.lineno,
                    message=f"Method '{method.name}' accepts {len(method.parameters)} parameters (> 4).",
                    suggestion="Group related parameters into a dataclass.",
                )
            )
        return issues
