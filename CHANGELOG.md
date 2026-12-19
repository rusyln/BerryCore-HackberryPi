# Changelog

## 1.3.1

- Fixed CI by tolerating platforms where psutil cannot read CPU frequency and updating the UI screen-count assertion for the Apps screen.
- Improved Telegram installation by refreshing APT metadata first and showing package-manager errors in the Apps screen.

## 1.3.0

- Fixed device identity overlap by placing the model and SoC/architecture on separate wrapped lines.
- Added the supplied CPU chip icon and Network Link SSID show/hide controls.
- Added network time synchronization, a user-login startup toggle, and a curated Telegram Desktop APT install/launch screen.

## 1.2.1

- Fixed overlap between the Hardware panel heading, CPU temperature readout, and fan mode controls by reserving title and control spacing.

## 1.2.0

- Replaced the fan speed slider with touch-friendly SMART, ECO, and TURBO presets with custom fan icons.
- SMART returns control to the kernel thermal policy; ECO uses 45% PWM and TURBO uses 100% PWM.

## 1.1.1

- Stabilized fan discovery by targeting the CM5 `cooling_fan` platform device instead of selecting arbitrary hwmon PWM channels.
- Made fan tachometer data optional and clarified manual/automatic controller mode in the UI.

## 1.1.0

- Added CPU temperature to the Hardware screen and an optional standard Linux hwmon fan control panel.
- Fan speed adjustment is bounded to 20–100%; the original controller mode is restored on exit.

## 1.0.0

- Initial public implementation of the BerryCore monitoring HUD, Linux telemetry collection, demo mode, installer, and packaging metadata.
