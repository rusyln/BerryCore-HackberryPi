"""Safe access to Linux hwmon PWM fan controls (no I2C probing)."""
from pathlib import Path

HWMON = Path('/sys/class/hwmon')

def _read(path):
    try:
        return path.read_text(encoding='ascii').strip()
    except OSError:
        return None

def discover_fan():
    """Return the first hwmon PWM channel paired with a fan tachometer."""
    try:
        devices = sorted(HWMON.glob('hwmon*'))
    except OSError:
        return None
    for device in devices:
        name = _read(device / 'name') or device.name
        for pwm in sorted(device.glob('pwm[0-9]*')):
            suffix = pwm.name[3:]
            if not suffix.isdigit() or not pwm.is_file():
                continue
            rpm_path = device / f'fan{suffix}_input'
            enable_path = device / f'{pwm.name}_enable'
            try:
                value = int(_read(pwm))
                enable = int(_read(enable_path)) if enable_path.exists() else None
                rpm_text = _read(rpm_path)
                rpm = int(rpm_text) if rpm_text is not None else None
            except (TypeError, ValueError):
                continue
            return {
                'available': True,
                'name': name,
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

def set_fan_percent(percent):
    """Set a discovered fan to a user-requested 0..100% manual PWM level.

    Only writes standard hwmon PWM nodes. Caller must run unprivileged; a
    permission error is returned to the UI rather than escalating privileges.
    """
    percent = int(percent)
    if not 20 <= percent <= 100:
        return False, 'Fan speed must be between 20 and 100 percent to avoid stopping the fan.'
    fan = discover_fan()
    if not fan or not fan.get('available'):
        return False, 'No Linux hwmon PWM fan control was detected.'
    if not fan.get('controllable'):
        return False, 'The detected fan does not expose a standard manual PWM control.'
    pwm_path = Path(fan['pwm_path'])
    enable_path = Path(fan['enable_path'])
    # Keep writes constrained to the discovered sysfs class and expected names.
    if pwm_path.parent.parent != HWMON or not pwm_path.name.startswith('pwm'):
        return False, 'The fan control path did not pass validation.'
    try:
        enable_path.write_text('1', encoding='ascii')  # Linux hwmon manual PWM mode.
        pwm_path.write_text(str(round(percent * 255 / 100)), encoding='ascii')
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
        Path(fan['enable_path']).write_text(str(int(mode)), encoding='ascii')
    except (OSError, ValueError):
        pass
