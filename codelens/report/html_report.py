"""Generates structured JSON and HTML analysis reports."""

import json
from dataclasses import asdict
from pathlib import Path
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

    def export_html(self, project: ProjectModel, output_path: str | Path) -> Path:
        """Render a self-contained HTML summary report."""
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        rows = "\n".join(
            f"<tr><td>{f.rule}</td><td>{f.severity}</td>"
            f"<td>{f.file_path}:{f.lineno}</td><td>{f.message}</td></tr>"
            for f in project.findings
        )
        if not rows:
            rows = "<tr><td colspan='4'>No code smells detected.</td></tr>"

        html = f"""<!DOCTYPE html>
<html lang="en">
<head><meta charset="utf-8"><title>CodeLens Report - {project.repo_name}</title>
<style>body{{font-family:sans-serif;margin:2rem}}table{{border-collapse:collapse;width:100%}}
th,td{{border:1px solid #ccc;padding:8px;text-align:left}}th{{background:#f4f4f4}}</style>
</head>
<body>
<h1>CodeLens Lite Report: {project.repo_name}</h1>
<p><strong>Modules Analyzed:</strong> {len(project.modules)} |
<strong>Total LOC:</strong> {project.total_loc} |
<strong>Findings:</strong> {len(project.findings)}</p>
<table>
<thead><tr><th>Rule</th><th>Severity</th><th>Location</th><th>Details</th></tr></thead>
<tbody>{rows}</tbody>
</table>
</body></html>"""
        out.write_text(html, encoding="utf-8")
        return out
