"""Every file referenced from a SKILL.md or the README must exist."""

import re
from pathlib import Path

LINK_RE = re.compile(r"\[[^\]]*\]\((?!https?://)([^)#]+)")
CODE_RE = re.compile(r"`((?:skills|tests)/[^`]+|README\.md|LICENSE)`")


def referenced_paths(text: str) -> set[str]:
    paths = set(LINK_RE.findall(text))
    paths |= set(CODE_RE.findall(text))
    return {p for p in paths if p and not p.startswith("#")}


def test_skill_references(repo_root: Path) -> None:
    missing: list[str] = []
    for skill_md in sorted((repo_root / "skills").rglob("SKILL.md")):
        for ref in referenced_paths(skill_md.read_text(encoding="utf-8")):
            if not (repo_root / ref).exists():
                missing.append(f"{skill_md.relative_to(repo_root)} -> {ref}")
    assert not missing, "broken references:\n" + "\n".join(missing)


def test_readme_references(repo_root: Path) -> None:
    readme = (repo_root / "README.md").read_text(encoding="utf-8")
    missing = [
        ref for ref in referenced_paths(readme) if not (repo_root / ref).exists()
    ]
    assert not missing, "broken README references:\n" + "\n".join(missing)
