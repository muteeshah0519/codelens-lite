"""Generates PlantUML class diagram markup from a ProjectModel."""

from codelens.models import ProjectModel


class PlantUMLGenerator:
    """Converts parsed classes, methods, and inheritance into PlantUML syntax."""

    def generate(self, project: ProjectModel) -> str:
        """Render a complete @startuml ... @enduml class diagram string."""
        lines: list[str] = ["@startuml", f"title {project.repo_name} Class Diagram", ""]
        defined_classes: set[str] = set()
        relations: list[str] = []

        for module in project.modules:
            for cls in module.classes:
                defined_classes.add(cls.name)
                lines.append(f"class {cls.name} {{")
                for method in cls.methods:
                    params = ", ".join(method.parameters)
                    lines.append(f"  +{method.name}({params})")
                lines.append("}")
                lines.append("")

                for base in cls.bases:
                    clean_base = base.split("[")[0].split(".")[-1]
                    relations.append((clean_base, cls.name))

        for parent, child in relations:
            if parent in defined_classes:
                lines.append(f"{parent} <|-- {child}")

        lines.append("@enduml")
        return "\n".join(lines) + "\n"
    