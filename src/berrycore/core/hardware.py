"""Read-only Linux hardware discovery helpers."""
from pathlib import Path
import re
import subprocess

def read_text_file(path):
    try:
        return Path(path).read_text(encoding="utf-8", errors="replace").replace("\0", "").strip() or None
    except OSError:
        return None

def run_command(args, timeout=3):
    try:
        result = subprocess.run(args, capture_output=True, text=True, timeout=timeout, check=True)
        return result.stdout.strip()
    except (OSError, subprocess.TimeoutExpired, subprocess.CalledProcessError):
        return None

def hardware_identity():
    model = read_text_file("/proc/device-tree/model")
    cpuinfo = read_text_file("/proc/cpuinfo") or ""
    match = re.search(r"^Model\s*:\s*(.+)$", cpuinfo, re.M | re.I)
    soc = None
    compatible = read_text_file("/proc/device-tree/compatible") or ""
    for token in compatible.replace("\n", " ").split():
        if "bcm" in token.lower():
            soc = token
            break
    return {"model": model or (match.group(1).strip() if match else None), "soc": soc, "revision": None}

def cpu_model():
    data = read_text_file("/proc/cpuinfo") or ""
    for line in data.splitlines():
        if line.lower().startswith(("model name", "hardware", "processor")) and ":" in line:
            val = line.split(":", 1)[1].strip()
            if val and not val.isdigit():
                return val
    return None
