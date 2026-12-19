"""Structured, best-effort telemetry collection."""
import json
import os
import platform
import shutil
import time
from pathlib import Path
import psutil
from .hardware import hardware_identity, cpu_model, read_text_file, run_command
from ..monitors.fan import discover_fan

def _temperature():
    candidates = []
    for zone in Path('/sys/class/thermal').glob('thermal_zone*'):
        kind = (read_text_file(zone / 'type') or '').lower()
        raw = read_text_file(zone / 'temp')
        try:
            value = float(raw) / 1000
        except (TypeError, ValueError):
            continue
        score = 2 if any(word in kind for word in ('cpu', 'soc', 'package')) else 1
        candidates.append((score, value))
    return max(candidates)[1] if candidates else None

def _battery():
    for node in Path('/sys/class/power_supply').glob('*'):
        if (read_text_file(node / 'type') or '').lower() != 'battery':
            continue
        try:
            pct = float(read_text_file(node / 'capacity'))
        except (TypeError, ValueError):
            pct = None
        status = read_text_file(node / 'status')
        return {"available": True, "percentage": pct, "charging": status == 'Charging' if status else None}
    return {"available": False, "percentage": None, "charging": None}

def collect(previous_net=None, elapsed=1.0):
    try:
        freq = psutil.cpu_freq()
    except (OSError, RuntimeError, SystemError, ValueError, psutil.Error):
        # Some platforms (including macOS) may expose no usable frequency data.
        freq = None
    vm = psutil.virtual_memory()
    disk = psutil.disk_usage('/')
    net = psutil.net_io_counters()
    prev_rx, prev_tx = previous_net or (net.bytes_recv, net.bytes_sent)
    elapsed = max(float(elapsed), .001)
    interfaces = psutil.net_if_addrs()
    stats = psutil.net_if_stats()
    active = [n for n, s in stats.items() if s.isup and n != 'lo']
    wireless = next((n for n in active if Path('/sys/class/net', n, 'wireless').exists()), None)
    ssid = None
    if wireless and shutil.which('iw'):
        out = run_command(['iw', 'dev', wireless, 'link']) or ''
        for line in out.splitlines():
            if 'SSID:' in line:
                ssid = line.split('SSID:', 1)[1].strip()
    ip4 = next((a.address for n in active for a in interfaces.get(n, []) if a.family == 2), None)
    model = hardware_identity()
    try:
        uptime = float((read_text_file('/proc/uptime') or '').split()[0])
    except (ValueError, IndexError):
        uptime = None
    meminfo = read_text_file('/etc/os-release') or ''
    osname = next((x.split('=',1)[1].strip('"') for x in meminfo.splitlines() if x.startswith('PRETTY_NAME=')), platform.system())
    return {
      "device": {**model, "architecture": platform.machine()},
      "cpu": {"model": cpu_model(), "cores": psutil.cpu_count(logical=True), "physical_cores": psutil.cpu_count(logical=False), "usage_percent": psutil.cpu_percent(), "per_core_usage": psutil.cpu_percent(percpu=True), "frequency_mhz": freq.current if freq else None, "maximum_frequency_mhz": freq.max if freq else None, "temperature_c": _temperature(), "throttled": None},
      "memory": {"total_bytes": vm.total, "used_bytes": vm.used, "available_bytes": vm.available, "usage_percent": vm.percent},
      "gpu": {"model": model.get('soc'), "frequency_mhz": None, "temperature_c": None, "driver": None},
      "storage": [{"mount": "/", "total_bytes": disk.total, "used_bytes": disk.used, "available_bytes": disk.free, "usage_percent": disk.percent}],
      "network": {"interfaces": active, "ssid": ssid, "ip_address": ip4, "download_bps": max(0, net.bytes_recv-prev_rx)/elapsed, "upload_bps": max(0, net.bytes_sent-prev_tx)/elapsed, "received_bytes": net.bytes_recv, "transmitted_bytes": net.bytes_sent},
      "battery": _battery(),
      "fan": discover_fan(),
      "system": {"os": osname, "kernel": platform.release(), "uptime_seconds": uptime, "hostname": platform.node(), "architecture": platform.machine(), "timestamp": time.time()}
    }
