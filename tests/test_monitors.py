from berrycore.core.hardware import read_text_file
from berrycore.core.telemetry import collect

def test_read_missing_path():
    assert read_text_file('/no/such/berrycore-path') is None

def test_collect_schema():
    data = collect()
    assert {'device','cpu','memory','gpu','storage','network','battery','system'} <= data.keys()
    assert isinstance(data['cpu']['per_core_usage'], list)
    assert isinstance(data['storage'], list)

def test_collect_tolerates_unavailable_cpu_frequency(monkeypatch):
    def unsupported_frequency():
        raise SystemError('frequency data unavailable')
    monkeypatch.setattr('berrycore.core.telemetry.psutil.cpu_freq', unsupported_frequency)
    data = collect()
    assert data['cpu']['frequency_mhz'] is None
    assert data['cpu']['maximum_frequency_mhz'] is None
