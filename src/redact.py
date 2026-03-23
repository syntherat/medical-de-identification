"""Redaction pipeline entry point and helper functions."""

from __future__ import annotations

import argparse
from itertools import islice
from pathlib import Path

from tqdm import tqdm

from .config import ANNOTATIONS_CSV, REDACTED_NOTES_DIR, ensure_output_dirs
from .load_data import iterate_records, load_annotations
from .span_utils import merge_and_resolve_overlaps, normalize_record_id_to_filename


def redact_text(note_text: str, spans: list[dict]) -> str:
    """Redact note text by replacing spans with [TYPE] tokens."""
    if not note_text:
        return note_text

    resolved_spans = merge_and_resolve_overlaps(spans)
    text_length = len(note_text)

    output_parts: list[str] = []
    cursor = 0

    for span in resolved_spans:
        begin = max(0, min(int(span["begin"]), text_length))
        end = max(0, min(int(span["end"]), text_length))

        if end <= begin:
            continue
        if begin < cursor:
            continue

        output_parts.append(note_text[cursor:begin])
        output_parts.append(f"[{span['type']}]")
        cursor = end

    output_parts.append(note_text[cursor:])
    return "".join(output_parts)


def write_redacted(record_id: str, redacted_text: str) -> Path:
    """Write a redacted note to outputs/redacted_notes and return path."""
    ensure_output_dirs()
    output_name = normalize_record_id_to_filename(record_id)
    output_path = REDACTED_NOTES_DIR / output_name
    output_path.write_text(redacted_text, encoding="utf-8")
    return output_path


def main() -> None:
    """CLI for generating redacted notes from annotations + raw notes."""
    parser = argparse.ArgumentParser(description="Run note redaction pipeline.")
    parser.add_argument(
        "--annotations",
        type=str,
        default=str(ANNOTATIONS_CSV),
        help="Path to annotations CSV.",
    )
    parser.add_argument(
        "--n_records",
        type=int,
        default=None,
        help="Optional max number of records to process.",
    )
    args = parser.parse_args()

    df = load_annotations(args.annotations)
    total_records = df["record_id"].nunique()

    records_iter = iterate_records(df)
    if args.n_records is not None:
        records_iter = islice(records_iter, args.n_records)
        progress_total = min(args.n_records, total_records)
    else:
        progress_total = total_records

    processed = 0
    missing_notes = 0

    for record_id, note_text, spans in tqdm(records_iter, total=progress_total, desc="Redacting"):
        if note_text is None:
            missing_notes += 1
            continue

        redacted = redact_text(note_text, spans)
        output_path = write_redacted(record_id, redacted)
        print(f"[INFO] Wrote redacted note: {output_path}")
        processed += 1

    print(
        "[INFO] Redaction complete. "
        f"Processed={processed}, MissingNotes={missing_notes}, OutputDir={REDACTED_NOTES_DIR}"
    )


if __name__ == "__main__":
    main()
