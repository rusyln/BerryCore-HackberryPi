# Hardware support

BerryCore detects device-tree model/compatibility, Linux architecture, `/proc/cpuinfo`, psutil counters, thermal zones, and power-supply battery nodes. It selects a thermal zone whose type indicates CPU, SoC, or package when available. Missing data is presented as `N/A`.

CPU temperature is shown on Overview and Hardware. Optional CM5 fan control targets `/sys/devices/platform/cooling_fan/hwmon/hwmon*/pwm1` and `pwm1_enable`, the Linux platform cooling-fan driver interface. `fan1_input` is optional; a tachometer is not required for control. SMART selects automatic thermal regulation, ECO selects fixed 45% PWM, and TURBO selects fixed 100% PWM. BerryCore does not probe arbitrary hwmon PWM channels or I²C addresses. Control may be restricted by sysfs permissions, and the controller mode observed at app startup is restored on exit. Hackberry's published base-board repository does not specify a built-in I²C fan controller; the CM5 active cooler is a separate four-wire PWM accessory.

| Device | Compatibility status |
|---|---|
| Hackberry Pi CM5 / CM4 | Intended; not verified on physical hardware |
| Raspberry Pi 4 / 5 | Intended; not verified on physical hardware |
| Kali/Debian ARM64 | Intended; not verified on ARM hardware here |
| Linux desktop | Development target; host smoke checks only |

`vcgencmd`, Fastfetch, and `iw` are optional. The application does not require firmware utilities or assume a wireless interface name.
