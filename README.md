# BerryCore

**A lightweight hardware monitoring HUD for Hackberry Pi and Linux.** BerryCore reads local system interfaces and renders a square cyber-industrial console with six screens. It works offline for monitoring, does not require root for ordinary use, and does not send telemetry anywhere.

> v1.3.0 · Python 3 · PyQt5 · Linux

## Features

- Live CPU utilization and frequency, memory and root filesystem usage, network byte-counter rates, uptime, and detected temperature/battery information.
- Overview, Hardware, Network, Storage, System, and Apps screens, plus demo mode for desktop development.
- Local procfs, sysfs, and psutil monitoring; only explicit fan mode selections write to the fan control interface.
- Keyboard shortcuts, touchscreen-sized navigation targets, windowed mode, and fullscreen mode.
- CPU temperature readout and SMART, ECO, and TURBO fan modes when the CM5 cooling-fan driver exposes its PWM control.
- Hardware identity labels wrap cleanly on the small square display; CPU temperature and fan controls have separate space.
- SSID show/hide, a network time-sync action, a login startup toggle, and an APT app installer for Telegram Desktop.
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

On Debian/Kali Linux:

```bash
git clone https://github.com/rusyln/BerryCore-HackberryPi.git
cd BerryCore-HackberryPi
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

## Fan modes

On the **Hardware** screen, use the fan-icon buttons:

| Mode | Behavior |
|---|---|
| SMART | Returns fan control to the Linux thermal policy |
| ECO | Sets a fixed 45% PWM duty |
| TURBO | Sets a fixed 100% PWM duty |

These controls require the CM5 `cooling_fan` driver and writable PWM sysfs permissions. BerryCore does not probe I²C addresses or control unrelated PWM devices. The original fan mode is restored when the app exits after a mode change. CPU temperature is shown in Overview and Hardware. A missing fan interface is shown as unavailable.

## Network, clock, and apps

SSID is hidden in the Network Link panel until **SHOW SSID** is selected; the Network screen has the same toggle. **System → Sync Clock From Network** enables the system NTP service through a graphical authorization prompt when available. The clock display uses the device's current local time and timezone.

The **Apps** screen can install or launch Telegram Desktop using configured APT repositories. The package is listed in Kali's [package tracker](https://pkg.kali.org/pkg/telegram-desktop). Installation requires `apt-get`, `pkexec`, network access, and administrator approval. When you choose Install, BerryCore refreshes APT package lists and installs Telegram; it does not upgrade the OS.

In **System → Startup**, turn on **Start BerryCore automatically when I log in** to create a user-local XDG autostart entry. It is off by default.

## Controls

| Key | Action |
|---|---|
| 1–5 | Overview, Hardware, Network, Storage, System |
| Tab / arrows | Move focus using normal Qt focus navigation |
| Enter | Activate focused control |
| F11 | Toggle fullscreen |
| Escape | Leave fullscreen |
| Ctrl+Q | Exit |
| 6 | Apps |

## Configuration and privacy

Settings are stored at `~/.config/berrycore/settings.json` (or `$XDG_CONFIG_HOME/berrycore/settings.json`); automatic startup is off by default. Monitoring runs locally. Hardware reads are read-only; fan modes, clock synchronization, and package installation are explicit local actions requested by the user. BerryCore does not alter network configuration, collect analytics, or upload telemetry. System report export is not implemented. Full serial, MAC, and address reporting is not emitted.

## Known limits

Fan control and network time synchronization may be unavailable or denied by system policy on a particular installation. The app restores the fan controller mode it observed at startup when it exits after changing modes. Other advanced fields (GPU clocks/driver, throttling flags, Wi-Fi signal/channel/frequency, per-device physical storage and disk I/O rates, report export, and configurable warning thresholds) depend on platform-specific interfaces and are not yet implemented. The UI has not been physically checked for 720×720 readability on Hackberry Pi hardware. Qt5 is required; install it through the distro package on ARM systems.

## Development

```bash
python3 -m pip install -r requirements-dev.txt
pytest
```

See [CONTRIBUTING.md](CONTRIBUTING.md), [SECURITY.md](SECURITY.md), and [third-party notices](THIRD_PARTY_NOTICES.md). License: MIT.
