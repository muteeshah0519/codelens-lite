"""Unit tests for PythonParser and PlantUMLGenerator."""

from pathlib import Path
from codelens.parser.python_parser import PythonParser
from codelens.uml.plantuml_gen import PlantUMLGenerator

SAMPLE_CODE = """class Animal:
    def speak(self):
        return "..."


class Dog(Animal):
    def fetch(self, item, speed):
        if speed > 5:
            return item
        return None
"""


def test_python_parser_extracts_classes_methods_and_complexity(tmp_path: Path) -> None:
    """Verify PythonParser extracts class hierarchy, parameters, and cyclomatic complexity."""
    sample_file = tmp_path / "animals.py"
    sample_file.write_text(SAMPLE_CODE, encoding="utf-8")

    project = PythonParser().parse_project(tmp_path)
    assert len(project.modules) == 1
    classes = {cls.name: cls for cls in project.modules[0].classes}
    assert set(classes.keys()) == {"Animal", "Dog"}
    assert classes["Dog"].bases == ["Animal"]

    fetch_method = classes["Dog"].methods[0]
    assert fetch_method.name == "fetch"
    assert fetch_method.parameters == ["item", "speed"]
    assert fetch_method.complexity == 2


def test_plantuml_generator_renders_classes_and_inheritance(tmp_path: Path) -> None:
    """Verify PlantUMLGenerator produces valid @startuml blocks and inheritance arrows."""
    sample_file = tmp_path / "animals.py"
    sample_file.write_text(SAMPLE_CODE, encoding="utf-8")

    project = PythonParser().parse_project(tmp_path)
    uml_output = PlantUMLGenerator().generate(project)

    assert uml_output.startswith("@startuml")
    assert "class Animal {" in uml_output
    assert "class Dog {" in uml_output
    assert "+fetch(item, speed)" in uml_output
    assert "Animal <|-- Dog" in uml_output
    assert uml_output.strip().endswith("@enduml")
