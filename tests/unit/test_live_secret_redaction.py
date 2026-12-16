"""The live test fixture must not expose its credential in pytest arguments."""
import importlib.util
from pathlib import Path
import sys


def test_live_fixture_repr_redacts_token():
    path = Path(__file__).resolve().parents[1] / "http" / "test_gh002_v3_live.py"
    spec = importlib.util.spec_from_file_location("gh002_live_redaction_fixture", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    try:
        spec.loader.exec_module(module)
        assert "example-secret-value" not in repr(module.SecretHolder("example-secret-value"))
    finally:
        sys.modules.pop(spec.name, None)
