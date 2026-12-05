"""Shared fixtures for the plan-b test suite."""

from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS = ["plan-b"]


@pytest.fixture(scope="session")
def repo_root() -> Path:
    return REPO_ROOT


@pytest.fixture(scope="session")
def skill_dirs(repo_root: Path) -> dict[str, Path]:
    return {name: repo_root / "skills" / name for name in SKILLS}
