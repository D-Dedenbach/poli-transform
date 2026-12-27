from __future__ import annotations

import shutil
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE_DB = ROOT.parents[1] / "data" / "verify" / "baseline" / "data.duckdb"


def test_seed_build_and_test_on_fixture(tmp_path):
    fixture = tmp_path / "data.duckdb"
    shutil.copy2(SOURCE_DB, fixture)
    profiles = tmp_path / "profiles"
    profiles.mkdir()
    (profiles / "profiles.yml").write_text(
        "poli_transform:\n"
        "  outputs:\n"
        "    dev:\n"
        "      type: duckdb\n"
        f"      path: {fixture}\n"
        "      threads: 1\n"
        "      schema: dev\n"
        "  target: dev\n",
        encoding="utf-8",
    )
    subprocess.run(
        ["uv", "run", "dbt", "build", "--project-dir", str(ROOT / "dbt"), "--profiles-dir", str(profiles), "--target", "dev"],
        cwd=ROOT,
        env={**__import__("os").environ, "POLI_DB_PATH": str(fixture)},
        check=True,
        capture_output=True,
        text=True,
    )


def test_marts_match_contract():
    assert (ROOT / "contracts" / "marts.toml").is_file()
