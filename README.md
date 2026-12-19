# BerryCore

**A lightweight hardware monitoring HUD for Hackberry Pi and Linux.** BerryCore reads local system interfaces and renders a square cyber-industrial console with five live screens. It works offline, does not require root, and does not send telemetry anywhere.

> v1.0.0 · Python 3 · PyQt5 · Linux

## Features

- Live CPU utilization and frequency, memory and root filesystem usage, network byte-counter rates, uptime, and detected temperature/battery information.
- Overview, Hardware, Network, Storage, and System screens, plus demo mode for desktop development.
- Read-only procfs, sysfs, and psutil monitoring; optional `iw` lookup for the connected SSID.
- Keyboard shortcuts, touchscreen-sized navigation targets, windowed mode, and fullscreen mode.
- CPU temperature readout and SMART, ECO, and TURBO fan modes when the CM5 cooling-fan driver exposes its PWM control.
- XDG settings location and Linux desktop launcher installer.

## Compatibility

| Platform | Status |
|---|---|
| Standard Linux desktop | Intended; development target |
| Kali Linux ARM64 / Debian ARM64 | Intended; distribution Qt packages used |
| Hackberry Pi CM4 / CM5 | Intended; not physically tested in this delivery environment |
| Raspberry Pi 4 / 5 | Intended; not physically tested |

No claim of physical CM5 validation is made. Device information is discovered at runtime; missing sensors show as `N/A`.

## Install

On Debian/Kali Linux, from a cloned checkout:

```bash
chmod +x install.sh
./install.sh
```

The installer checks Python and apt dependencies, uses `python3-venv` with system site packages so PyQt5 remains distribution-provided, and places the launcher in `~/.local/bin`. It may request sudo only for apt dependencies. It never upgrades the operating system.

Manual development install:

```bash
sudo apt install python3-venv python3-pyqt5 python3-psutil
python3 -m venv --system-site-packages .venv
.venv/bin/pip install -e .
.venv/bin/berrycore --demo
```

See [installation notes](docs/INSTALLATION.md) and [hardware support](docs/HARDWARE_SUPPORT.md).

## Launch

```text
berrycore                 # windowed by default on general Linux desktops
berrycore --fullscreen
berrycore --windowed
berrycore --demo
berrycore --version
berrycore --diagnostics
```

`--demo` deliberately supplies simulated readings and shows a DEMO badge. It is never selected automatically.

## Controls

| Key | Action |
|---|---|
| 1–5 | Overview, Hardware, Network, Storage, System |
| Tab / arrows | Move focus using normal Qt focus navigation |
| Enter | Activate focused control |
| F11 | Toggle fullscreen |
| Escape | Leave fullscreen |
| Ctrl+Q | Exit |

## Configuration and privacy

Settings are stored at `~/.config/berrycore/settings.json`; defaults are in `src/berrycore/config/defaults.json`. Automatic startup is off. Monitoring is local and read-only. Reports, network configuration changes, analytics, and uploads are not implemented in this initial release. Full serial, MAC, and address reporting is not emitted.

## Known limits

Fan modes target the CM5 platform `cooling_fan` hwmon device when the kernel exposes it. SMART selects the driver's automatic thermal control, ECO uses fixed 45% PWM, and TURBO uses fixed 100% PWM. BerryCore does not guess I²C addresses or protocols. Fan control may be unavailable or denied by permissions on a particular installation. The app restores the controller mode it observed at startup when it exits after changing modes. Other advanced fields (GPU clocks/driver, throttling flags, Wi-Fi signal/channel/frequency, per-device physical storage and disk I/O rates, report export, and settings UI) depend on platform-specific interfaces and are not yet implemented. The UI has not been physically checked for 720×720 readability on Hackberry Pi hardware. Qt5 is required; install it through the distro package on ARM systems.

## Development

```bash
python3 -m pip install -r requirements-dev.txt
pytest
```

See [CONTRIBUTING.md](CONTRIBUTING.md), [SECURITY.md](SECURITY.md), and [third-party notices](THIRD_PARTY_NOTICES.md). License: MIT.
