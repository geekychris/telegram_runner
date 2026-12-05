"""TELER-2: a clean checkout must be able to install what the suite needs."""

import tomllib
from pathlib import Path


def test_pyproject_declares_pytest_in_an_extra():
    data = tomllib.loads(
        (Path(__file__).resolve().parent.parent / "pyproject.toml").read_text()
    )
    extras = data["project"].get("optional-dependencies", {})
    declared = [d.lower() for deps in extras.values() for d in deps]
    assert any(d.startswith("pytest") for d in declared), (
        "pyproject.toml declares no extra providing pytest, so `pip install -e .[test]` "
        "cannot give a clean checkout a runnable test suite"
    )
