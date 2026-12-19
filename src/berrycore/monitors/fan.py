"""Hackberry/CM5 fan control through the Raspberry Pi cooling_fan driver.

The HackberryPi base board does not define a fan I2C protocol. CM5 active
coolers use the CM5 PWM fan signal; when the kernel driver is enabled Linux
publishes it below /sys/devices/platform/cooling_fan/hwmon. We intentionally
target only that device instead of whichever generic hwmon PWM appears first.
"""
from pathlib import Path

FAN_DEVICE = Path('/sys/devices/platform/cooling_fan/hwmon')

def _read(path):
    try:
        return path.read_text(encoding='ascii').strip()
    except OSError:
        return None

def discover_fan():
    """Return the CM5 platform cooling fan, if the kernel exposes it."""
    try:
        devices = sorted(FAN_DEVICE.glob('hwmon*'))
    except OSError:
        return None
    for device in devices:
        pwm = device / 'pwm1'
        enable_path = device / 'pwm1_enable'
        rpm_path = device / 'fan1_input'
        try:
            value = int(_read(pwm))
            enable = int(_read(enable_path)) if enable_path.exists() else None
            rpm_text = _read(rpm_path)
            rpm = int(rpm_text) if rpm_text is not None else None
        except (TypeError, ValueError):
            continue
        return {
            'available': True,
            'name': _read(device / 'name') or 'CM5 cooling_fan',
            'pwm_path': str(pwm),
            'enable_path': str(enable_path) if enable_path.exists() else None,
            'rpm': rpm,
            'pwm': value,
            'percent': round(value * 100 / 255),
            'mode': enable,
            'controllable': pwm.exists() and enable_path.exists(),
            'error': None,
        }
    return {'available': False, 'name': None, 'rpm': None, 'pwm': None,
            'percent': None, 'mode': None, 'controllable': False, 'error': None}

FAN_MODES = {'SMART': None, 'ECO': 45, 'TURBO': 100}

def set_fan_mode(mode):
    """Apply SMART automatic, ECO 45%, or TURBO 100% CM5 fan operation."""
    mode = str(mode).upper()
    if mode not in FAN_MODES:
        return False, 'Unsupported fan mode.'
    fan = discover_fan()
    if not fan or not fan.get('available'):
        return False, 'No CM5 cooling_fan control was detected.'
    if not fan.get('controllable'):
        return False, 'The detected fan does not expose a supported mode control.'
    pwm_path = Path(fan['pwm_path'])
    enable_path = Path(fan['enable_path'])
    # Keep writes constrained to the known platform driver and its one channel.
    try:
        pwm_path.resolve(strict=True).relative_to(FAN_DEVICE.resolve(strict=True))
        enable_path.resolve(strict=True).relative_to(FAN_DEVICE.resolve(strict=True))
    except (OSError, ValueError):
        return False, 'The fan control path did not pass validation.'
    if pwm_path.name != 'pwm1' or enable_path.name != 'pwm1_enable':
        return False, 'The fan control path did not pass validation.'
    try:
        if mode == 'SMART':
            # hwmon mode 2 returns the fan to the driver's thermal policy.
            enable_path.write_text('2', encoding='ascii')
        else:
            # hwmon mode 1 selects manual PWM before applying the fixed mode.
            enable_path.write_text('1', encoding='ascii')
            pwm_path.write_text(str(round(FAN_MODES[mode] * 255 / 100)), encoding='ascii')
    except OSError as exc:
        return False, f'Fan control unavailable: {exc.strerror or exc}.'
    return True, None

def restore_fan_mode(mode):
    """Restore the controller mode captured when BerryCore started."""
    if mode is None:
        return
    fan = discover_fan()
    if not fan or not fan.get('enable_path'):
        return
    try:
        enable_path = Path(fan['enable_path'])
        enable_path.resolve(strict=True).relative_to(FAN_DEVICE.resolve(strict=True))
        enable_path.write_text(str(int(mode)), encoding='ascii')
    except (OSError, ValueError):
        pass
