"""Data loading utilities for annotations and note text."""

from __future__ import annotations

from pathlib import Path
from typing import Iterator

import pandas as pd

from .config import ANNOTATIONS_CSV, NOTE_EXTENSIONS, RAW_NOTES_DIR
from .span_utils import normalize_record_id_to_filename


REQUIRED_COLUMNS = {"record_id", "begin", "length", "type"}


def load_annotations(path: str | Path = ANNOTATIONS_CSV) -> pd.DataFrame:
    """Load and validate annotation CSV into a pandas DataFrame."""
    csv_path = Path(path)
    if not csv_path.exists():
        raise FileNotFoundError(f"Annotations file not found: {csv_path}")

    df = pd.read_csv(csv_path, dtype={"record_id": "string", "type": "string"})
    missing_cols = REQUIRED_COLUMNS - set(df.columns)
    if missing_cols:
        raise ValueError(f"Missing required columns in annotations CSV: {missing_cols}")

    df = df[list(REQUIRED_COLUMNS)].copy()
    df["begin"] = pd.to_numeric(df["begin"], errors="coerce")
    df["length"] = pd.to_numeric(df["length"], errors="coerce")

    before = len(df)
    df = df.dropna(subset=["record_id", "begin", "length", "type"])
    df["begin"] = df["begin"].astype(int)
    df["length"] = df["length"].astype(int)
    df = df[df["length"] > 0]
    dropped = before - len(df)

    if dropped:
        print(f"[INFO] Dropped {dropped} invalid annotation rows.")

    return df


def load_note_text(record_id: str) -> str | None:
    """Load note text for a record_id; return None and log when missing."""
    normalized_name = normalize_record_id_to_filename(record_id)
    primary_path = RAW_NOTES_DIR / normalized_name

    candidate_paths: list[Path] = [primary_path]

    stem = Path(normalized_name).stem
    for extension in NOTE_EXTENSIONS:
        candidate_paths.append(RAW_NOTES_DIR / f"{stem}{extension}")

    for path in candidate_paths:
        if path.exists() and path.is_file():
            return path.read_text(encoding="utf-8", errors="replace")

    pattern_matches = list(RAW_NOTES_DIR.glob(f"{stem}.*"))
    for path in pattern_matches:
        if path.is_file():
            print(f"[INFO] Using fallback note file for {record_id}: {path.name}")
            return path.read_text(encoding="utf-8", errors="replace")

    print(f"[WARN] Missing note file for record_id={record_id!r} (expected {normalized_name})")
    return None


def iterate_records(df: pd.DataFrame) -> Iterator[tuple[str, str | None, list[dict]]]:
    """Yield (record_id, note_text, spans) grouped from annotations."""
    grouped = df.groupby("record_id", sort=False)

    for record_id, group in grouped:
        note_text = load_note_text(str(record_id))

        spans = [
            {
                "begin": int(row.begin),
                "end": int(row.begin + row.length),
                "type": str(row.type),
            }
            for row in group.itertuples(index=False)
        ]

        yield str(record_id), note_text, spans
