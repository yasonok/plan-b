"""The README names the skill and its failure mode, and its install steps exist."""

from pathlib import Path

NAME = "plan-b"
FAILURE_MODE = "The tool breaks"
SKILL_LINK = f"skills/{NAME}/SKILL.md"


def test_readme_names_the_skill(repo_root: Path) -> None:
    text = (repo_root / "README.md").read_text(encoding="utf-8")
    assert NAME in text, "README does not mention the skill"
    assert SKILL_LINK in text, "README does not link the SKILL.md"


def test_readme_covers_the_failure_mode(repo_root: Path) -> None:
    text = (repo_root / "README.md").read_text(encoding="utf-8")
    assert FAILURE_MODE in text, (
        f"README does not cover the failure mode: {FAILURE_MODE}"
    )


def test_readme_install_steps(repo_root: Path) -> None:
    text = (repo_root / "README.md").read_text(encoding="utf-8")
    for step in (
        "git clone",
        "cp -r skills/*",
        "python -m pytest",
        "ruff check",
        "requirements-dev.txt",
    ):
        assert step in text, f"README install section is missing: {step}"
