# Installation

The supported automated installer currently targets Debian-family systems with apt and distro packages `python3-pyqt5` and `python3-psutil`. It creates an isolated virtual environment with `--system-site-packages`, installs BerryCore without replacing distro Qt, and writes XDG-local launch files. Other distributions can use their native Qt5/Python packages and `pip install .` in a compatible environment.

Run `berrycore --diagnostics` after installation to inspect optional interfaces and tools.
