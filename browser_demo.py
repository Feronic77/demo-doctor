import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
import doctor as doctor



def run_demo(tool, data):
    if tool != "doctor" or not isinstance(data, dict):
        raise ValueError("Invalid input or endpoint.")
    name = {"ready": "demo.json", "missing": "broken.json"}.get(data.get("sample"))
    if name is None:
        raise ValueError("Choose a sample project.")
    findings = doctor.inspect(ROOT / "example" / name)
    return {"findings": findings, "passed": not findings}
