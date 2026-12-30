# Home Assistant Blueprints Guidelines (Master Rulebook)

All AI interactions, blueprints, documentation, validation scripts, and workflows in this repository (`mj-ha-blueprints`) MUST strictly adhere to this rulebook.

---

## 1. Core mandates (Mandatory across all files)

### 1.1 Casing: Sentence case everywhere
- All documentation, README headings, descriptions, blueprint names, input names, input section names, option labels, changelog entries, and comments MUST use **Sentence case**.
- **Exceptions**: Proper nouns, brand names, and technical acronyms (`Home Assistant`, `HACS`, `GitHub`, `IKEA`, `RODRET`, `E2201`, `ZHA`, `Zigbee`, `Reolink`, `Android`, `iOS`, `YAML`, `MIT`, `URL`, `LED`, `AI`, `UI`).

### 1.2 Strict prohibition of emojis (NO EMOJIS)
- Do NOT use emojis anywhere in YAML, Python, Markdown, commit messages, release notes, or code comments. Use Material Design Icons (`mdi:`) for blueprint section icons.

### 1.3 100 % standalone and zero personal data
- Every blueprint in this repository MUST work out of the box via Home Assistant's 1-click **Import blueprint** button without requiring custom Jinja macros, personal scripts, or private integrations.
- NEVER include personal entity IDs, names, private calendars, addresses, coordinates, domains, or installation-specific device IDs.

### 1.4 Blueprint `source_url` and input API stability
- Every blueprint MUST declare `blueprint.source_url` matching its exact canonical GitHub URL (`https://github.com/mathias-jakobsen/mj-ha-blueprints/blob/main/blueprints/<domain>/<name>.yaml`) so Home Assistant's **Re-import blueprint** and **Blueprints Updater** work reliably.
- Never rename or move published blueprint YAML paths under `blueprints/`.
- Treat `!input` keys as a public API: never rename or remove published input keys, and always provide safe `default:` values for newly added optional inputs.

### 1.5 Trigger variables safety and selector hygiene
- Store static configuration inputs under `trigger_variables:` using the `config_<descriptor>` prefix.
- NEVER place `action`, `condition`, or `trigger` selectors in `trigger_variables:` (Home Assistant evaluates `trigger_variables:` in `LimitedTemplateEnvironment`).
- Every selector with `multiple: true` MUST specify an explicit `default: []`.
- Every blueprint description MUST follow the 4-section Markdown structure (`## Summary`, `## Key features`, `## Requirements`, `## Usage notes`).

---

## 2. Validation and sync workflow

- **Mandatory local validation before every commit**:
  ```bash
  python3 scripts/validate.py
  ```
- **GitHub Actions**: `.github/workflows/validate.yaml` runs `python3 scripts/validate.py` on every push to `main` and every pull request.
- **Local testing against `mj-ha-config`**: Run `./sync-local-blueprints` from `mj-ha-config/` to validate and copy blueprints into `mj-ha-config/config/blueprints/<domain>/mathias-jakobsen/<name>.yaml` (matching Home Assistant's native 1-click import path).
