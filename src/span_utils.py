"""Utility helpers for record-id normalization and span overlap resolution."""

from __future__ import annotations

import re
from typing import Any


def normalize_record_id_to_filename(record_id: Any) -> str:
    """Map a record_id to a safe note filename.

    Pipes are converted to underscores and any remaining non-alphanumeric
    characters are replaced with underscores.
    """
    raw = "" if record_id is None else str(record_id).strip()
    safe = raw.replace("|", "_")
    safe = re.sub(r"[^0-9A-Za-z_]+", "_", safe)
    safe = re.sub(r"_+", "_", safe).strip("_")

    if not safe:
        safe = "unknown_record"

    return f"{safe}.txt"


def merge_and_resolve_overlaps(spans: list[dict]) -> list[dict]:
    """Sort spans and resolve overlaps.

    Rules:
    - Sort by begin ascending.
    - For overlapping spans, keep the longer span.
    - If lengths are equal, keep the earlier-begin span.
    - Skip conflicting overlaps and log decisions.
    """
    normalized: list[dict] = []

    for idx, span in enumerate(spans):
        try:
            begin = int(span["begin"])
            end = int(span["end"])
            span_type = str(span["type"])
        except (KeyError, TypeError, ValueError) as exc:
            print(f"[WARN] Invalid span at index {idx}: {span!r}. Error: {exc}")
            continue

        if begin < 0 or end <= begin:
            print(f"[WARN] Skipping out-of-range span: {span}")
            continue

        normalized.append({"begin": begin, "end": end, "type": span_type})

    normalized.sort(key=lambda item: (item["begin"], -(item["end"] - item["begin"])))

    resolved: list[dict] = []
    for span in normalized:
        if not resolved:
            resolved.append(span)
            continue

        last = resolved[-1]
        if span["begin"] >= last["end"]:
            resolved.append(span)
            continue

        last_len = last["end"] - last["begin"]
        curr_len = span["end"] - span["begin"]

        if curr_len > last_len:
            print(
                "[WARN] Overlap resolved by keeping longer span: "
                f"old={last}, new={span}"
            )
            resolved[-1] = span
        else:
            print(
                "[WARN] Overlap resolved by keeping existing span: "
                f"kept={last}, skipped={span}"
            )

    return resolved
