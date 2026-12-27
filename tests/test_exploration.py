from pathlib import Path


def test_no_reference_to_removed_modules():
    root = Path(__file__).resolve().parents[1]
    for path in (root / "exploration").glob("*"):
        if path.is_file():
            text = path.read_text(encoding="utf-8", errors="ignore")
            assert "backend.configs" not in text
