#!/usr/bin/env python3
"""Repository checks for the Tweem Claude plugin (standard library only).

    python3 scripts/validate.py          # check
    python3 scripts/validate.py --sync   # copy shared references into skills, then check

Complements `claude plugin validate plugins/tweem --strict`, which checks the manifest
schema and the plugin directory rules.
"""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGIN = ROOT / "plugins" / "tweem"
SHARED = ROOT / "references"
SKILLS = PLUGIN / "skills"
EXPECTED_SKILLS = {
    "assigned-approvals", "assigned-tasks", "expense-analysis",
    "hours-and-absences", "my-time-off", "my-workday", "people-management",
    "request-follow-up", "work-planning",
}
FORBIDDEN_NAMES = {".DS_Store", "Thumbs.db", "desktop.ini", "__MACOSX"}
LINK = re.compile(r"\]\(([^)#\s]+)(?:#[^)]*)?\)")
errors: list[str] = []


def fail(msg: str) -> None:
    errors.append(msg)


def frontmatter(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        fail(f"{path}: missing front matter")
        return {}
    data = {}
    for line in m.group(1).splitlines():
        key, sep, value = line.partition(": ")
        if not sep:
            fail(f"{path}: unsupported front matter line {line!r}")
            continue
        data[key.strip()] = value.strip()
    return data


def linked_shared(skill_md: Path) -> set[str]:
    names = set()
    for target in LINK.findall(skill_md.read_text(encoding="utf-8")):
        if target.startswith("references/") and (SHARED / target.split("/", 1)[1]).exists():
            names.add(target.split("/", 1)[1])
    return names


def repo_files() -> list[Path]:
    """Files that would be committed: tracked or untracked but not ignored."""
    try:
        out = subprocess.run(
            ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
            cwd=ROOT, capture_output=True, check=True,
        ).stdout.decode("utf-8")
        return [ROOT / name for name in out.split("\0") if name and (ROOT / name).exists()]
    except (OSError, subprocess.CalledProcessError):
        return [p for p in ROOT.rglob("*") if ".git" not in p.relative_to(ROOT).parts]


def sync() -> None:
    for skill in sorted(p for p in SKILLS.iterdir() if p.is_dir()):
        for name in linked_shared(skill / "SKILL.md"):
            (skill / "references").mkdir(exist_ok=True)
            shutil.copyfile(SHARED / name, skill / "references" / name)


def check() -> None:
    for rel in ("plugins/tweem/.claude-plugin/plugin.json", ".claude-plugin/marketplace.json", "plugins/tweem/.mcp.json"):
        try:
            json.loads((ROOT / rel).read_text(encoding="utf-8"))
        except Exception as exc:  # noqa: BLE001
            fail(f"{rel}: {exc}")

    manifest = json.loads((PLUGIN / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
    icon = manifest.get("icon")
    if icon and not (PLUGIN / icon).is_file():
        fail(f"plugin.json icon not found: {icon}")

    mcp = json.loads((PLUGIN / ".mcp.json").read_text(encoding="utf-8"))
    for name, server in mcp.get("mcpServers", {}).items():
        if server.get("type") != "http" or not str(server.get("url", "")).startswith("https://"):
            fail(f".mcp.json {name}: expected type http and an https url")

    found = {p.name for p in SKILLS.iterdir() if p.is_dir()}
    if found != EXPECTED_SKILLS:
        fail(f"skills differ from expected: +{sorted(found - EXPECTED_SKILLS)} -{sorted(EXPECTED_SKILLS - found)}")

    for skill in sorted(SKILLS.iterdir()):
        md = skill / "SKILL.md"
        if not md.is_file():
            fail(f"{skill}: missing SKILL.md")
            continue
        fm = frontmatter(md)
        if fm.get("name") != skill.name:
            fail(f"{md}: name {fm.get('name')!r} must match folder {skill.name!r}")
        desc = fm.get("description", "")
        if not desc or len(desc) > 1024:
            fail(f"{md}: description missing or longer than 1024 characters")
        for target in LINK.findall(md.read_text(encoding="utf-8")):
            if "://" in target:
                continue
            if ".." in target:
                fail(f"{md}: link leaves the skill folder: {target}")
            elif not (skill / target).exists():
                fail(f"{md}: broken link {target}")
        for name in linked_shared(md):
            copy = skill / "references" / name
            if not copy.is_file() or copy.read_bytes() != (SHARED / name).read_bytes():
                fail(f"{copy}: out of sync with references/{name} (run with --sync)")

    for path in repo_files():
        if path.name in FORBIDDEN_NAMES or FORBIDDEN_NAMES & set(path.relative_to(ROOT).parts):
            fail(f"{path}: system file must not be committed")
        if path.is_file() and path.suffix not in {".png", ".svg"} and path.stat().st_size > 256 * 1024:
            fail(f"{path}: larger than 256 KiB")

    readme = ROOT / "README.md"
    prose = re.sub(r"```.*?```", "", readme.read_text(encoding="utf-8"), flags=re.S)
    if len(prose.split()) < 40:
        fail("README.md: fewer than 40 words outside code blocks")
    for lic in (ROOT / "LICENSE", PLUGIN / "LICENSE"):
        if not lic.is_file():
            fail(f"{lic}: missing")
    market = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))
    if market["plugins"][0].get("source") != "./plugins/tweem":
        fail("marketplace.json: source must be ./plugins/tweem")
    for path in PLUGIN.rglob("*"):
        if path.is_file() and path.suffix in {".py", ".sh", ".js", ".ts", ".exe"}:
            fail(f"{path}: scripts are not allowed inside the plugin folder")


if __name__ == "__main__":
    if "--sync" in sys.argv[1:]:
        sync()
    check()
    for e in errors:
        print(f"ERROR {e}")
    print("OK" if not errors else f"{len(errors)} error(s)")
    sys.exit(1 if errors else 0)
