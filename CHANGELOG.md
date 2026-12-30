# Changelog

All notable changes to this repository are documented in this file.

## [2026-12-30]

### Fixed
- **Reolink camera detection notification**: Made `input_target_detection_sensors` mandatory (removed empty `default: []`) so direct state trigger validation passes Blueprints Updater compatibility checks with zero repair warnings.

### Added
- **IKEA RODRET E2201 wireless dimmer**: Published standalone ZHA automation blueprint with single press, optional virtual double press, hold repeat loop, release handling, and debounce filtering.
- **Automation reload listener**: Published standalone lifecycle dispatch blueprint with inline target resolution, single-save reload filtering, startup settle delay, and automation turn-on detection.
- **Reolink camera detection notification**: Published standalone actionable push notification blueprint with automatic camera stream, siren, and floodlight resolution, snapshot capture, arrival suppression, and native Companion App button handling.
- **Repository validation and CI**: Added `scripts/validate.py`, `.github/workflows/validate.yaml`, 1-click My Home Assistant import badges, and canonical `source_url` support for Home Assistant re-import and Blueprints Updater.
