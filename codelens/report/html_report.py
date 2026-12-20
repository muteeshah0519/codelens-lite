"""Generates structured JSON and HTML analysis reports."""

import html
import json
from dataclasses import asdict
from pathlib import Path
from typing import Sequence

from codelens.models import ProjectModel


class ReportGenerator:
    """Exports ProjectModel metrics and findings to JSON and HTML."""

    def export_json(self, project: ProjectModel, output_path: str | Path) -> Path:
        """Write full project metrics and findings to a JSON file."""
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        payload = asdict(project)
        payload["total_loc"] = project.total_loc
        out.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        return out

    def export_html(
        self,
        project: ProjectModel,
        output_path: str | Path,
        diagram_paths: Sequence[str | Path] | None = None,
    ) -> Path:
        """Render a self-contained HTML summary report."""
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        class_count = sum(len(mod.classes) for mod in project.modules)
        method_count = sum(
            len(mod.functions) + sum(len(cls.methods) for cls in mod.classes)
            for mod in project.modules
        )
        finding_rows = self._build_finding_rows(project)
        module_rows = self._build_module_rows(project)
        diagrams_html = self._build_diagrams_section(diagram_paths or [])
        repo_name = html.escape(project.repo_name)

        document = f"""<!DOCTYPE html>
<html lang="en">
<head><meta charset="utf-8"><title>CodeLens Report - {repo_name}</title>
<style>body{{font-family:sans-serif;margin:2rem}}
table{{border-collapse:collapse;width:100%;margin-bottom:1.5rem}}
th,td{{border:1px solid #ccc;padding:8px;text-align:left}}
th{{background:#f4f4f4}}h2{{margin-top:1.5rem}}</style>
</head>
<body>
<h1>CodeLens Lite Report: {repo_name}</h1>
<p><strong>Modules:</strong> {len(project.modules)} |
<strong>Total LOC:</strong> {project.total_loc} |
<strong>Classes:</strong> {class_count} |
<strong>Functions/Methods:</strong> {method_count} |
<strong>Findings:</strong> {len(project.findings)}</p>
<h2>Code Smells</h2>
<table>
<thead><tr><th>Rule</th><th>Severity</th><th>Location</th>
<th>Details</th><th>Suggestion</th></tr></thead>
<tbody>{finding_rows}</tbody>
</table>
<h2>Module Metrics</h2>
<table>
<thead><tr><th>Module</th><th>LOC</th><th>Classes</th>
<th>Functions/Methods</th><th>Max Complexity</th></tr></thead>
<tbody>{module_rows}</tbody>
</table>
{diagrams_html}
</body></html>"""
        out.write_text(document, encoding="utf-8")
        return out

    @staticmethod
    def _build_finding_rows(project: ProjectModel) -> str:
        """Format detected smell findings as HTML table rows."""
        if not project.findings:
            return "<tr><td colspan='5'>No code smells detected.</td></tr>"
        return "\n".join(
            "<tr>"
            f"<td>{html.escape(f.rule)}</td>"
            f"<td>{html.escape(f.severity)}</td>"
            f"<td>{html.escape(f.file_path)}:{f.lineno}</td>"
            f"<td>{html.escape(f.message)}</td>"
            f"<td>{html.escape(f.suggestion)}</td>"
            "</tr>"
            for f in project.findings
        )

    @staticmethod
    def _build_module_rows(project: ProjectModel) -> str:
        """Format per-module metrics as HTML table rows."""
        if not project.modules:
            return "<tr><td colspan='5'>No Python modules found.</td></tr>"
        rows = []
        for mod in project.modules:
            all_methods = list(mod.functions)
            for cls in mod.classes:
                all_methods.extend(cls.methods)
            max_cc = max((m.complexity for m in all_methods), default=0)
            rows.append(
                "<tr>"
                f"<td>{html.escape(mod.path)}</td>"
                f"<td>{mod.loc}</td>"
                f"<td>{len(mod.classes)}</td>"
                f"<td>{len(all_methods)}</td>"
                f"<td>{max_cc}</td>"
                "</tr>"
            )
        return "\n".join(rows)

    @staticmethod
    def _build_diagrams_section(diagram_paths: Sequence[str | Path]) -> str:
        """Render links to generated diagram files when available."""
        if not diagram_paths:
            return ""
        items = "".join(
            f'<li><a href="{html.escape(Path(path).name)}">'
            f"{html.escape(str(path))}</a></li>"
            for path in diagram_paths
        )
        return f"<h2>Generated Diagrams</h2><ul>{items}</ul>"
