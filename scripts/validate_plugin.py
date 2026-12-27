#!/usr/bin/env python3
"""Validate PaperLedger plugin manifests, MCP configs, skills, rules, and hygiene."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXPECTED_MCP_URL = "https://paperledger.my/mcp"

ALLOWED_ANTIGRAVITY_KEYS = {
    "$schema",
    "name",
    "displayName",
    "display_name",
    "description",
    "version",
    "disabled",
    "logo",
    "suggestedPrompts",
    "suggested_prompts",
    "skills",
    "author",
    "homepage",
    "repository",
    "license",
    "keywords",
    "extensions",
}
REQUIRED_MARKETPLACE_KEYS = ("name", "displayName", "version", "description", "logo", "author")
KEBAB_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
LOGO_EXTS = {".png", ".svg", ".jpg", ".jpeg", ".webp"}
SECRET_PATTERNS = [
    re.compile(r"pl_live_[A-Za-z0-9]{12,}"),
    re.compile(r"sk_(?:live|test)_[A-Za-z0-9]{12,}"),
    re.compile(r"rk_(?:live|test)_[A-Za-z0-9]{12,}"),
    re.compile(r"ghp_[A-Za-z0-9]{20,}"),
]
DASH_RE = re.compile(r"[\u2013\u2014]")
TEXT_EXTS = {".json", ".md", ".mdc", ".svg", ".yml", ".yaml", ".txt", ".py"}


def load_json(path: Path, errors: list[str]) -> dict | None:
    if not path.is_file():
        errors.append(f"Missing required file: {path.relative_to(ROOT)}")
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        errors.append(f"Invalid JSON in {path.relative_to(ROOT)}: {exc}")
        return None
    if not isinstance(data, dict):
        errors.append(f"Expected JSON object in {path.relative_to(ROOT)}")
        return None
    return data


def parse_frontmatter(text: str) -> dict[str, str] | None:
    if not text.startswith("---\n") and not text.startswith("---\r\n"):
        return None
    parts = re.split(r"^---\s*$", text, maxsplit=2, flags=re.MULTILINE)
    if len(parts) < 3:
        return None
    raw = parts[1]
    fields: dict[str, str] = {}
    current_key: str | None = None
    buf: list[str] = []
    for line in raw.splitlines():
        m = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if m and not line.startswith((" ", "\t")):
            if current_key is not None:
                fields[current_key] = " ".join(buf).strip()
            current_key = m.group(1)
            val = m.group(2).strip()
            buf = [] if val in (">-", ">", "|", "|-") else [val.strip("'\"")]
        elif current_key is not None and line.startswith((" ", "\t")):
            buf.append(line.strip())
    if current_key is not None:
        fields[current_key] = " ".join(buf).strip()
    return fields


def validate() -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    # 1. Antigravity manifest
    if (ROOT / "plugin.json").exists():
        warnings.append("Root plugin.json exists alongside .antigravity-plugin/plugin.json (will be shadowed).")

    ag = load_json(ROOT / ".antigravity-plugin" / "plugin.json", errors)
    ag_version = None
    if ag is not None:
        unknown = sorted(set(ag.keys()) - ALLOWED_ANTIGRAVITY_KEYS)
        if unknown:
            errors.append(f"Unknown keys in .antigravity-plugin/plugin.json: {', '.join(unknown)}")
        for k in REQUIRED_MARKETPLACE_KEYS:
            if not ag.get(k):
                errors.append(f"Missing required Marketplace key '{k}' in .antigravity-plugin/plugin.json")
        name = ag.get("name", "")
        if not isinstance(name, str) or not KEBAB_RE.match(name):
            errors.append(f"Plugin name '{name}' must be lowercase kebab-case")
        ag_version = ag.get("version")
        display_name = ag.get("displayName", "")
        if isinstance(display_name, str) and display_name.lower().startswith(
            ("antigravity", "gemini", "claude", "cursor")
        ):
            errors.append(f"displayName '{display_name}' must not start with a client brand prefix")
        desc = ag.get("description", "")
        if not isinstance(desc, str) or not (20 <= len(desc) <= 200):
            warnings.append(f"description length is {len(str(desc))} chars (recommended 120-160)")
        prompts = ag.get("suggestedPrompts")
        if prompts is not None:
            if not isinstance(prompts, list) or len(prompts) > 3 or not all(
                isinstance(p, str) and p.strip() for p in prompts
            ):
                errors.append("suggestedPrompts must be a list of at most 3 non-empty strings")
        logo = ag.get("logo")
        if isinstance(logo, str):
            logo_path = ROOT / logo
            if Path(logo).is_absolute() or logo.startswith(("http://", "https://")):
                errors.append(f"logo must be a relative path inside the plugin: {logo}")
            elif logo_path.suffix.lower() not in LOGO_EXTS:
                errors.append(f"logo extension not supported: {logo}")
            elif not logo_path.is_file():
                errors.append(f"logo file does not exist: {logo}")
        author = ag.get("author")
        if isinstance(author, dict):
            url = author.get("url", "")
            if url and not str(url).startswith("https://"):
                errors.append(f"author.url must use https://: {url}")
        for url_key in ("homepage", "repository"):
            val = ag.get(url_key)
            if val and not str(val).startswith("https://"):
                errors.append(f"{url_key} must use https://: {val}")

    # 2. MCP configs
    ag_mcp = load_json(ROOT / "mcp_config.json", errors)
    if ag_mcp is not None:
        srv = (ag_mcp.get("mcpServers") or {}).get("paperledger") or {}
        if srv.get("serverUrl") != EXPECTED_MCP_URL:
            errors.append(f"mcp_config.json serverUrl must equal {EXPECTED_MCP_URL}")

    std_mcp = load_json(ROOT / ".mcp.json", errors)
    if std_mcp is not None:
        srv = (std_mcp.get("mcpServers") or {}).get("paperledger") or {}
        if srv.get("type") != "http" or srv.get("url") != EXPECTED_MCP_URL:
            errors.append(f".mcp.json must declare type='http' and url='{EXPECTED_MCP_URL}'")

    # 3. Companion manifests keep version in sync
    for rel in (".claude-plugin/plugin.json", ".cursor-plugin/plugin.json"):
        data = load_json(ROOT / rel, errors)
        if data is not None and ag_version is not None and data.get("version") != ag_version:
            errors.append(f"{rel} version '{data.get('version')}' does not match .antigravity-plugin version '{ag_version}'")

    # 4. Skills
    skills_dir = ROOT / "skills"
    skill_dirs = sorted(p for p in skills_dir.iterdir() if p.is_dir()) if skills_dir.is_dir() else []
    if not skill_dirs:
        errors.append("No skills found under skills/")
    for sd in skill_dirs:
        skill_md = sd / "SKILL.md"
        if not skill_md.is_file():
            errors.append(f"Missing SKILL.md in {sd.relative_to(ROOT)}")
            continue
        text = skill_md.read_text(encoding="utf-8")
        fm = parse_frontmatter(text)
        if not fm:
            errors.append(f"Missing or malformed YAML frontmatter in {skill_md.relative_to(ROOT)}")
            continue
        sname = fm.get("name", "")
        sdesc = fm.get("description", "")
        if sname != sd.name:
            errors.append(f"{skill_md.relative_to(ROOT)}: frontmatter name '{sname}' != folder '{sd.name}'")
        if not KEBAB_RE.match(sname) or not (1 <= len(sname) <= 64):
            errors.append(f"{skill_md.relative_to(ROOT)}: invalid skill name '{sname}'")
        if not (1 <= len(sdesc) <= 1024):
            errors.append(f"{skill_md.relative_to(ROOT)}: description length must be 1-1024 chars")
        for ref_match in re.findall(r"`(references/[A-Za-z0-9._/-]+)`", text):
            if not (sd / ref_match).is_file():
                errors.append(f"{skill_md.relative_to(ROOT)}: broken reference '{ref_match}'")

    # 5. Always-on rule (no frontmatter)
    agents_rule = ROOT / "rules" / "AGENTS.md"
    if not agents_rule.is_file():
        errors.append("Missing rules/AGENTS.md")
    else:
        rtext = agents_rule.read_text(encoding="utf-8")
        if rtext.lstrip().startswith("---"):
            errors.append("rules/AGENTS.md must be plain markdown with no YAML frontmatter")

    # 6. Cursor rule frontmatter
    cursor_rule = ROOT / ".cursor" / "rules" / "paperledger.mdc"
    if cursor_rule.is_file():
        cfm = parse_frontmatter(cursor_rule.read_text(encoding="utf-8"))
        if not cfm or "description" not in cfm:
            errors.append(".cursor/rules/paperledger.mdc must include YAML frontmatter with description")

    # 7. Hygiene: secrets + em/en-dashes
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file() or ".git" in path.parts or path.name == "validate_plugin.py":
            continue
        if path.suffix.lower() not in TEXT_EXTS:
            continue
        content = path.read_text(encoding="utf-8", errors="ignore")
        rel = path.relative_to(ROOT)
        for pat in SECRET_PATTERNS:
            if pat.search(content):
                errors.append(f"Potential secret detected in {rel}")
        if DASH_RE.search(content):
            errors.append(f"Em-dash or en-dash found in {rel}")

    return errors, warnings


def main() -> int:
    errors, warnings = validate()
    for w in warnings:
        print(f"WARNING: {w}")
    for e in errors:
        print(f"ERROR: {e}")
    if errors:
        print(f"\nValidation failed with {len(errors)} error(s) and {len(warnings)} warning(s).")
        return 1
    print(f"OK: PaperLedger plugin bundle validated ({len(warnings)} warning(s)).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
