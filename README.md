# poli-transform

Independent transformation component for dbt models and optional classification scripts.

## Purpose

Build the shared DuckDB mart tables from `raw` and `pdf` contracts.

## Prerequisites

- Python 3.12
- `uv`
- `POLI_DB_PATH` pointing to an existing database file

## Setup

```bash
uv sync
uv sync --extra classifier  # only for classifier scripts
```

## Verification

```bash
uv run pytest tests
```

## Exclusions

This component does not load source data or serve HTTP endpoints.
