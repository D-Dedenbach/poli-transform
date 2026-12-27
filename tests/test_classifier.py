import pytest
import runpy
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
module = runpy.run_path(str(ROOT / "transform_scripts" / "classifier.py"))
get_db_path = module["get_db_path"]


def test_uses_configured_db_and_fails_if_missing(monkeypatch, tmp_path):
    monkeypatch.delenv("POLI_DB_PATH", raising=False)
    with pytest.raises(RuntimeError, match="POLI_DB_PATH"):
        get_db_path()
    missing = tmp_path / "missing.duckdb"
    monkeypatch.setenv("POLI_DB_PATH", str(missing))
    with pytest.raises(RuntimeError, match="does not exist"):
        get_db_path()
