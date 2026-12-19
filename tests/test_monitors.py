from berrycore.core.hardware import read_text_file
from berrycore.core.telemetry import collect

def test_read_missing_path():
    assert read_text_file('/no/such/berrycore-path') is None

def test_collect_schema():
    data = collect()
    assert {'device','cpu','memory','gpu','storage','network','battery','system'} <= data.keys()
    assert isinstance(data['cpu']['per_core_usage'], list)
    assert isinstance(data['storage'], list)
