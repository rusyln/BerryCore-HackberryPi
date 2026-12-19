# Troubleshooting

- **Qt missing:** Install the distro `python3-pyqt5` package and use a venv created with `--system-site-packages`.
- **No sensor values:** Linux drivers may not expose thermal or battery data; BerryCore shows `N/A` in that case.
- **No SSID:** Install `iw`; SSID access also depends on the active interface and permissions provided by the system.
- **Desktop command not found:** Ensure `~/.local/bin` is on `PATH`, then open a new shell.
- **Unexpected readings:** Run `berrycore --diagnostics`; report the OS, kernel, architecture, and whether the result is from demo mode.
