#!/usr/bin/env python3
"""Lint the YAML frontmatter of every skills/*/SKILL.md.

Rules (from the Agent Skills specification, https://agentskills.io/specification):
  - SKILL.md starts with a YAML frontmatter block delimited by '---' lines.
  - 'name' is required, kebab-case, 1-64 chars, no leading/trailing/consecutive
    hyphens, and matches the skill's folder name.
  - 'description' is required, non-empty, at most 1024 characters.

Passes when skills/ is missing or contains no skills.
"""
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
KEBAB = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
NAME_MAX = 64
DESC_MAX = 1024
GITHUB = "--github" in sys.argv

errors: list[str] = []


def err(path: Path, msg: str) -> None:
    rel = path.relative_to(ROOT)
    errors.append(f"::error file={rel}::{rel}: {msg}" if GITHUB else f"ERROR {rel}: {msg}")


def parse_frontmatter(path: Path, text: str):
    lines = text.lstrip("\ufeff").splitlines()
    if not lines or lines[0].strip() != "---":
        err(path, "missing YAML frontmatter (file must start with a '---' line)")
        return None
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() in ("---", "..."):
            end = i
            break
    if end is None:
        err(path, "frontmatter is not closed (no closing '---' line)")
        return None
    block = "\n".join(lines[1:end])
    try:
        data = yaml.safe_load(block)
    except yaml.YAMLError as e:
        err(path, f"frontmatter is not valid YAML: {str(e).splitlines()[0]}")
        return None
    if not isinstance(data, dict):
        err(path, "frontmatter must be a YAML mapping")
        return None
    return data


def check_skill(folder: Path) -> None:
    skill = folder / "SKILL.md"
    if not KEBAB.match(folder.name):
        err(folder, "folder name must be kebab-case (lowercase letters, digits, single hyphens)")
    if not skill.is_file():
        err(folder, "missing SKILL.md")
        return
    data = parse_frontmatter(skill, skill.read_text(encoding="utf-8"))
    if data is None:
        return

    name = data.get("name")
    if name is None:
        err(skill, "frontmatter is missing 'name'")
    elif not isinstance(name, str) or not name.strip():
        err(skill, "'name' must be a non-empty string")
    else:
        if len(name) > NAME_MAX:
            err(skill, f"'name' is {len(name)} characters; max is {NAME_MAX}")
        if not KEBAB.match(name):
            err(skill, "'name' must be kebab-case (lowercase letters, digits, single hyphens)")
        if name != folder.name:
            err(skill, f"'name' ({name!r}) must match the folder name ({folder.name!r})")

    desc = data.get("description")
    if desc is None:
        err(skill, "frontmatter is missing 'description'")
    elif not isinstance(desc, str) or not desc.strip():
        err(skill, "'description' must be a non-empty string")
    elif len(desc.strip()) > DESC_MAX:
        err(skill, f"'description' is {len(desc.strip())} characters; max is {DESC_MAX}")


def main() -> int:
    if not SKILLS.is_dir():
        print("skills/ not found; nothing to lint.")
        return 0
    folders = []
    for entry in sorted(SKILLS.iterdir()):
        if entry.is_dir():
            folders.append(entry)
        elif entry.name.startswith("."):
            continue  # e.g. .gitkeep
        else:
            err(entry, "unexpected file directly under skills/; put skills in skills/<kebab-name>/")
    for folder in folders:
        check_skill(folder)

    if errors:
        print("\n".join(errors))
        print(f"Frontmatter lint failed with {len(errors)} error(s).")
        return 1
    print(f"Frontmatter lint passed ({len(folders)} skill(s) checked).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
