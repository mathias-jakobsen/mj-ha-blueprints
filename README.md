# Home Assistant Blueprints

[![Validate](https://github.com/mathias-jakobsen/mj-ha-blueprints/actions/workflows/validate.yaml/badge.svg)](https://github.com/mathias-jakobsen/mj-ha-blueprints/actions/workflows/validate.yaml)
[![License](https://img.shields.io/github/license/mathias-jakobsen/mj-ha-blueprints)](LICENSE)

Standalone, reusable Home Assistant automation blueprints designed for everyday reliability, zero external dependencies, 1-click import, and automatic in-place updates via Home Assistant's Re-import blueprint or Blueprints Updater.

## Blueprints overview

| Blueprint | Domain | Requirements | Import |
| :--- | :--- | :--- | :--- |
| [MJ - Device - IKEA RODRET E2201 wireless dimmer](#mj---device---ikea-rodret-e2201-wireless-dimmer) | Automation | ZHA, HA 2024.10+ | [![Open your Home Assistant instance and show the blueprint import dialog with a specific blueprint pre-filled.](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fmathias-jakobsen%2Fmj-ha-blueprints%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fikea_rodret_e2201.yaml) |
| [MJ - Security - Reolink camera detection notification](#mj---security---reolink-camera-detection-notification) | Automation | Reolink, Mobile App, HA 2024.10+ | [![Open your Home Assistant instance and show the blueprint import dialog with a specific blueprint pre-filled.](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fmathias-jakobsen%2Fmj-ha-blueprints%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Freolink_camera_detection_notification.yaml) |
| [MJ - System - Automation reload listener](#mj---system---automation-reload-listener) | Automation | HA 2024.10+ | [![Open your Home Assistant instance and show the blueprint import dialog with a specific blueprint pre-filled.](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fmathias-jakobsen%2Fmj-ha-blueprints%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fautomation_reload_listener.yaml) |

## Installation and updates

### Import with one click

1. Click the **Import blueprint** button next to any blueprint in the table above.
2. Review the preview in Home Assistant and click **Import blueprint**.
3. Create a new automation from the imported blueprint under **Settings -> Automations & scenes -> Blueprints**.

### Keep blueprints updated

Every blueprint in this repository includes a stable canonical `source_url` pointing directly to `main`:

- **Built-in Home Assistant updates**: Open **Settings -> Automations & scenes -> Blueprints**, open the three-dot menu on an imported blueprint, and click **Re-import blueprint**.
- **Automatic update tracking**: Install [Blueprints Updater](https://github.com/AlexxIT/BlueprintsUpdater) (or any compatible Home Assistant blueprint updater integration) to automatically detect and apply updates from this repository without breaking existing automations.

<details>
<summary>Manual installation</summary>

1. Download the desired `.yaml` file from `blueprints/automation/`.
2. Copy it into your Home Assistant `/config/blueprints/automation/mathias-jakobsen/` folder.
3. Reload automations or restart Home Assistant, then create an automation from the blueprint in the UI.

</details>

## Included blueprints

### MJ - Device - IKEA RODRET E2201 wireless dimmer

File: [`blueprints/automation/ikea_rodret_e2201.yaml`](blueprints/automation/ikea_rodret_e2201.yaml)

Controls both buttons (`I` / on / dim up and `O` / off / dim down) on an IKEA RODRET (E2201) wireless dimmer paired via ZHA.

- Supports single press, optional virtual double press (zero added latency when disabled), hold, continuous hold repeat loop, and release actions.
- Includes stateless debounce filtering to absorb duplicate Zigbee frames and top-level device filtering to avoid unrelated ZHA event contention.
- Exports `trigger_device_id`, `trigger_area_id`, and `trigger_area_name` for use inside button actions.

### MJ - System - Automation reload listener

File: [`blueprints/automation/automation_reload_listener.yaml`](blueprints/automation/automation_reload_listener.yaml)

Centralizes Home Assistant startup, automation reload, and automation turn-on lifecycle dispatch for automations that need to re-synchronize state (such as status indicators or mode-driven automations).

- Listens to Home Assistant's native `automation_reloaded` event and filters by `last_changed` recency so saving a single automation in the UI only triggers that automation.
- Optionally triggers target automations when they are turned back on via `automation.turn_on` or `automation.toggle`.
- Waits for a configurable settle delay on Home Assistant startup and injects `lifecycle_source` (`startup` or `reload`) into downstream automations.

### MJ - Security - Reolink camera detection notification

File: [`blueprints/automation/reolink_camera_detection_notification.yaml`](blueprints/automation/reolink_camera_detection_notification.yaml)

Sends standalone actionable push notifications with camera snapshots to Android and iOS Companion App devices when a Reolink motion or AI detection binary sensor triggers.

- Automatically resolves the camera stream (preferring Clear high-definition over Balanced and Fluent), siren, and floodlight entities on the triggering Reolink device.
- Includes configurable notification cooldown and home arrival suppression to prevent alerts when residents or vehicles arrive home.
- Supports up to three interactive buttons (defaulting to turning on the camera siren and floodlight) with native response waiting and automatic notification cleanup on press.

## Validation

Run the repository validation suite locally before committing changes:

```bash
python3 scripts/validate.py
```

## License

Licensed under the [MIT License](LICENSE).
