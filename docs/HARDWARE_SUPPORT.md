# Hardware support

BerryCore detects device-tree model/compatibility, Linux architecture, `/proc/cpuinfo`, psutil counters, thermal zones, and power-supply battery nodes. It selects a thermal zone whose type indicates CPU, SoC, or package when available. Missing data is presented as `N/A`.

| Device | Compatibility status |
|---|---|
| Hackberry Pi CM5 / CM4 | Intended; not verified on physical hardware |
| Raspberry Pi 4 / 5 | Intended; not verified on physical hardware |
| Kali/Debian ARM64 | Intended; not verified on ARM hardware here |
| Linux desktop | Development target; host smoke checks only |

`vcgencmd`, Fastfetch, and `iw` are optional. The application does not require firmware utilities or assume a wireless interface name.
