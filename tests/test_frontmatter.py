"""Every SKILL.md has valid frontmatter and the required sections."""

import re
from pathlib import Path

import pytest

from conftest import SKILLS

REQUIRED_SECTIONS = ["When to use", "Method", "Worked example"]
MAX_LINES = 120  # grill-me style: small surface, the method matters


def parse_frontmatter(text: str) -> dict[str, str]:
    assert text.startswith("---\n"), "SKILL.md must start with YAML frontmatter"
    body = text[4:]
    end = body.index("\n---")
    frontmatter: dict[str, str] = {}
    for line in body[:end].splitlines():
        key, _, value = line.partition(": ")
        assert value, f"frontmatter line has no value: {line!r}"
        frontmatter[key.strip()] = value.strip().strip('"')
    return frontmatter


@pytest.mark.parametrize("name", SKILLS)
def test_frontmatter(skill_dirs: dict[str, Path], name: str) -> None:
    skill_md = skill_dirs[name] / "SKILL.md"
    assert skill_md.exists(), f"missing {skill_md}"
    frontmatter = parse_frontmatter(skill_md.read_text(encoding="utf-8"))
    assert frontmatter.get("name") == name, "frontmatter name must match the folder"
    description = frontmatter.get("description", "")
    assert description, "frontmatter needs a one-line description"
    assert "\n" not in description, "description must be one line"
    assert description.endswith("."), "description must end with a period"
    assert not re.match(r"(?i)^(i|you)\s", description), (
        "description must be third person"
    )
    assert not re.search(r"(?i)\b(i|you|we)\b", description), (
        "description must be third person"
    )


@pytest.mark.parametrize("name", SKILLS)
def test_required_sections(skill_dirs: dict[str, Path], name: str) -> None:
    text = (skill_dirs[name] / "SKILL.md").read_text(encoding="utf-8")
    for section in REQUIRED_SECTIONS:
        assert f"## {section}" in text, f"{name} is missing the '{section}' section"


@pytest.mark.parametrize("name", SKILLS)
def test_skill_stays_small(skill_dirs: dict[str, Path], name: str) -> None:
    lines = (skill_dirs[name] / "SKILL.md").read_text(encoding="utf-8").splitlines()
    assert len(lines) <= MAX_LINES, (
        f"{name} has {len(lines)} lines, over the {MAX_LINES} limit"
    )
