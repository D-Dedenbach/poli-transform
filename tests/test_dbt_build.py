from __future__ import annotations

import shutil
import subprocess
import os
import tomllib
import duckdb
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
def test_seed_build_and_test_on_fixture(tmp_path):
    fixture = tmp_path / "data.duckdb"
    conn = duckdb.connect(str(fixture))
    conn.execute("create schema raw")
    conn.execute("create schema pdf")
    for contract_name in ("raw.toml", "pdf.toml"):
        contract = tomllib.loads((ROOT / "contracts" / "consumed" / contract_name).read_text(encoding="utf-8"))
        for table_name, fields in contract["tables"].items():
            columns = []
            for field, field_type in fields.items():
                sql_type = {
                    "BIGINT": "BIGINT",
                    "VARCHAR": "VARCHAR",
                    "TSTZ": "TIMESTAMPTZ",
                    "DOUBLE": "DOUBLE",
                    "INTEGER": "INTEGER",
                    "BOOLEAN": "BOOLEAN",
                    "BIGINT[]": "BIGINT[]",
                    "VARCHAR[]": "VARCHAR[]",
                }.get(field_type, "VARCHAR")
                columns.append(f'"{field}" {sql_type}')
            schema = "raw" if contract_name == "raw.toml" else "pdf"
            conn.execute(f'create table {schema}.{table_name} ({", ".join(columns)})')
    conn.close()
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
    )
    contract = tomllib.loads((ROOT / "contracts" / "marts.toml").read_text(encoding="utf-8"))
    assert contract["version"] == "1.1"
    assert contract["tables"]["app_poll_outcome"]["case_title"] == "VARCHAR"
    with duckdb.connect(str(fixture), read_only=True) as connection:
        actual = {
            row[0]
            for row in connection.execute(
                "select column_name from information_schema.columns "
                "where table_schema = 'dev' and table_name = 'app_poll_outcome'"
            ).fetchall()
        }
    assert set(contract["tables"]["app_poll_outcome"]) <= actual


def test_marts_match_contract():
    assert (ROOT / "contracts" / "marts.toml").is_file()
