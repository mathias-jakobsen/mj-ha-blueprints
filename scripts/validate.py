#!/usr/bin/env python3
"""Validate Home Assistant blueprints, metadata, documentation, and hygiene."""

from __future__ import annotations

import pathlib
import re
import sys
import urllib.parse
import yaml

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
BLUEPRINTS_DIR = REPO_ROOT / "blueprints"
REPO_OWNER = "mathias-jakobsen"
REPO_NAME = "mj-ha-blueprints"
GITHUB_BLOB_PREFIX = f"https://github.com/{REPO_OWNER}/{REPO_NAME}/blob/main/"

EMOJI_RE = re.compile(
    "["
    "\U0001F300-\U0001FAFF"
    "\U00002702-\U000027B0"
    "\U000024C2-\U0001F251"
    "]+",
    flags=re.UNICODE,
)

PERSONAL_DATA_PATTERNS = [
    r"\bmathias_phone\b",
    r"\bditte_phone\b",
    r"\bditte_illeborg\b",
    r"\bmathias_private\b",
    r"\bhubert\b",
    r"\bkamma\b",
    r"\bmatjak/tools\.jinja\b",
    r"\bmatjak/dynamic_scene\.jinja\b",
    r"\bscript\.notifications_universal_handler\b",
    r"\bscript\.notifications_actionable_handler\b",
    r"\b004cfbab7eba692f3520497950486644\b",
    r"\bdb4d83ad695ad92a66498c60e42a6173\b",
    r"\bsexy_time\b",
]

PROPER_NOUN_ALLOWLIST = {
    "Home", "Assistant", "Blueprints", "IKEA", "RODRET", "E2201", "ZHA",
    "Zigbee", "Reolink", "GitHub", "HACS", "YAML", "MIT", "LED", "LEDs",
    "Android", "iOS", "AI", "UI", "URL", "CI", "Updater", "Companion",
    "App", "My", "Re-import", "MJ",
}

REQUIRED_README_SECTIONS = [
    "## Blueprints overview",
    "## Installation and updates",
    "## Included blueprints",
    "## Validation",
    "## License",
]


class BlueprintYamlLoader(yaml.SafeLoader):
    """YAML loader that supports Home Assistant !input tags."""


def _input_constructor(loader: yaml.Loader, node: yaml.Node) -> dict[str, object]:
    return {"__input__": loader.construct_scalar(node)}


BlueprintYamlLoader.add_constructor("!input", _input_constructor)


def iter_inputs(input_map: dict[str, object]) -> dict[str, dict[str, object]]:
    """Flatten top-level and sectioned blueprint inputs into key -> definition."""
    flattened: dict[str, dict[str, object]] = {}
    for key, value in input_map.items():
        if not isinstance(value, dict):
            continue
        nested = value.get("input")
        if isinstance(nested, dict):
            flattened.update(iter_inputs(nested))
        else:
            flattened[key] = value
    return flattened


def check_sentence_case_heading(heading_text: str) -> bool:
    """Verify Sentence case (per segment separated by ' - ', ': ', or ' / ') for a Markdown heading."""
    clean = re.sub(r"`[^`]+`", "", heading_text).strip()
    segments = [seg.strip() for seg in re.split(r"\s+-\s+|:\s+|\s+/\s+", clean) if seg.strip()]
    for segment in segments:
        words = [w.strip("():,.-/") for w in segment.split() if w.strip("():,.-/")]
        if not words:
            continue
        for word in words[1:]:
            if word in PROPER_NOUN_ALLOWLIST:
                continue
            if word.isupper() and len(word) <= 5:
                continue
            if word[0].isupper():
                return False
    return True


def validate_blueprints(errors: list[str]) -> list[pathlib.Path]:
    """Validate all YAML blueprints under blueprints/."""
    blueprint_files = sorted(BLUEPRINTS_DIR.rglob("*.yaml"))
    if not blueprint_files:
        errors.append("No blueprint YAML files found under blueprints/.")
        return []

    for bp_path in blueprint_files:
        rel_path = bp_path.relative_to(REPO_ROOT).as_posix()
        raw_text = bp_path.read_text(encoding="utf-8")

        if EMOJI_RE.search(raw_text):
            errors.append(f"{rel_path}: Emoji detected (emojis are strictly forbidden).")

        for pat in PERSONAL_DATA_PATTERNS:
            if re.search(pat, raw_text, flags=re.IGNORECASE):
                errors.append(f"{rel_path}: Disallowed personal or external dependency reference matching '{pat}'.")

        try:
            data = yaml.load(raw_text, Loader=BlueprintYamlLoader)
        except yaml.YAMLError as err:
            errors.append(f"{rel_path}: YAML parse error: {err}")
            continue

        if not isinstance(data, dict) or not isinstance(data.get("blueprint"), dict):
            errors.append(f"{rel_path}: Missing top-level 'blueprint:' mapping.")
            continue

        bp = data["blueprint"]
        expected_domain = bp_path.parent.name
        if bp.get("domain") != expected_domain:
            errors.append(f"{rel_path}: blueprint.domain '{bp.get('domain')}' does not match folder '{expected_domain}'.")

        if not bp.get("name"):
            errors.append(f"{rel_path}: Missing blueprint.name.")

        if bp.get("author") != REPO_OWNER:
            errors.append(f"{rel_path}: blueprint.author must be '{REPO_OWNER}', found '{bp.get('author')}'.")

        expected_url = f"{GITHUB_BLOB_PREFIX}{rel_path}"
        if bp.get("source_url") != expected_url:
            errors.append(f"{rel_path}: blueprint.source_url must be '{expected_url}', found '{bp.get('source_url')}'.")

        ha_meta = bp.get("homeassistant")
        if not isinstance(ha_meta, dict) or not ha_meta.get("min_version"):
            errors.append(f"{rel_path}: Missing blueprint.homeassistant.min_version.")

        description = str(bp.get("description", ""))
        for section in ("## Summary", "## Key features", "## Requirements", "## Usage notes"):
            if section not in description:
                errors.append(f"{rel_path}: Blueprint description missing required section '{section}'.")

        # Find inputs referenced directly in triggers[].entity_id or triggers[].device_id
        # (Blueprints Updater flags default: [] on direct trigger entity/device inputs as unsafe)
        direct_trigger_inputs: set[str] = set()
        triggers_raw = data.get("triggers", [])
        if isinstance(triggers_raw, list):
            for trig in triggers_raw:
                if not isinstance(trig, dict):
                    continue
                for key in ("entity_id", "device_id"):
                    val = trig.get(key)
                    if isinstance(val, dict) and "__input__" in val:
                        direct_trigger_inputs.add(str(val["__input__"]))

        # Validate inputs and trigger_variables safety
        inputs_raw = bp.get("input", {})
        flat_inputs = iter_inputs(inputs_raw if isinstance(inputs_raw, dict) else {})
        disallowed_in_tv: set[str] = set()

        for input_key, input_def in flat_inputs.items():
            selector = input_def.get("selector")
            if isinstance(selector, dict):
                if any(k in selector for k in ("action", "condition", "trigger")):
                    disallowed_in_tv.add(input_key)
                if input_key in direct_trigger_inputs:
                    if "default" in input_def and input_def["default"] in ([], "", None):
                        errors.append(
                            f"{rel_path}: Direct trigger input '{input_key}' must be mandatory (cannot default to empty {input_def['default']!r})."
                        )
                else:
                    for sel_cfg in selector.values():
                        if isinstance(sel_cfg, dict) and sel_cfg.get("multiple") is True:
                            if "default" not in input_def:
                                errors.append(
                                    f"{rel_path}: Input '{input_key}' uses multiple: true without explicit default."
                                )

        tv = data.get("trigger_variables", {})
        if isinstance(tv, dict):
            for tv_key, tv_val in tv.items():
                if isinstance(tv_val, dict) and "__input__" in tv_val:
                    ref_input = str(tv_val["__input__"])
                    if ref_input in disallowed_in_tv:
                        errors.append(
                            f"{rel_path}: trigger_variables.{tv_key} references action/condition/trigger selector '{ref_input}'."
                        )

        # Ensure no legacy 'service:' action calls (allow event_data.service for call_service triggers)
        for lineno, line in enumerate(raw_text.splitlines(), 1):
            stripped = line.strip()
            if stripped.startswith("- service:") or (stripped.startswith("service:") and "event_data" not in "\n".join(raw_text.splitlines()[max(0, lineno - 4):lineno])):
                errors.append(f"{rel_path}:{lineno}: Legacy 'service:' key detected; use 'action:'.")

    return blueprint_files


def validate_docs_and_repo(blueprint_files: list[pathlib.Path], errors: list[str]) -> None:
    """Validate README.md, LICENSE, CHANGELOG.md, badges, and emojis across the repository."""
    readme_path = REPO_ROOT / "README.md"
    license_path = REPO_ROOT / "LICENSE"
    changelog_path = REPO_ROOT / "CHANGELOG.md"

    for req_file in (readme_path, license_path, changelog_path):
        if not req_file.exists():
            errors.append(f"Missing required root file: {req_file.name}")

    if not readme_path.exists():
        return

    readme = readme_path.read_text(encoding="utf-8")

    # Zero emojis across all text files
    for text_file in list(REPO_ROOT.glob("*.md")) + list((REPO_ROOT / "scripts").glob("*.py")):
        if EMOJI_RE.search(text_file.read_text(encoding="utf-8")):
            errors.append(f"{text_file.relative_to(REPO_ROOT)}: Emoji detected.")

    # Required badges
    validate_badge = f"https://github.com/{REPO_OWNER}/{REPO_NAME}/actions/workflows/validate.yaml/badge.svg"
    license_badge = f"https://img.shields.io/github/license/{REPO_OWNER}/{REPO_NAME}"
    if validate_badge not in readme:
        errors.append("README.md: Missing GitHub Actions Validate badge.")
    if license_badge not in readme:
        errors.append("README.md: Missing GitHub License badge.")

    # Required sections in canonical order
    last_pos = -1
    for sec in REQUIRED_README_SECTIONS:
        pos = readme.find(sec)
        if pos == -1:
            errors.append(f"README.md: Missing required section '{sec}'.")
        elif pos < last_pos:
            errors.append(f"README.md: Section '{sec}' is out of canonical order.")
        else:
            last_pos = pos

    # Sentence case on ## and ### headings
    for lineno, line in enumerate(readme.splitlines(), 1):
        if line.startswith("## ") or line.startswith("### "):
            heading_text = line.lstrip("#").strip()
            if not check_sentence_case_heading(heading_text):
                errors.append(f"README.md:{lineno}: Heading is not Sentence case: '{heading_text}'.")

    # Every blueprint must have a matching 1-click My Home Assistant import badge
    for bp_path in blueprint_files:
        rel_path = bp_path.relative_to(REPO_ROOT).as_posix()
        expected_blob_url = f"{GITHUB_BLOB_PREFIX}{rel_path}"
        encoded_url = urllib.parse.quote(expected_blob_url, safe="")
        expected_redirect = f"https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url={encoded_url}"
        if expected_redirect not in readme:
            errors.append(f"README.md: Missing 1-click My Home Assistant import link for {rel_path}.")


def main() -> int:
    errors: list[str] = []
    blueprint_files = validate_blueprints(errors)
    validate_docs_and_repo(blueprint_files, errors)

    if errors:
        print("Validation FAILED:")
        for err in errors:
            print(f"  - {err}")
        return 1

    print(f"Validation PASSED ({len(blueprint_files)} blueprints checked, 0 errors).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
