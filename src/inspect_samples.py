   """Inspect annotation spans and redaction previews for sample records."""

from __future__ import annotations

import argparse
import random
from itertools import islice

import spacy
from tqdm import tqdm

from .config import ANNOTATIONS_CSV, DEFAULT_PREVIEW_CHARS, DEFAULT_SAMPLE_RECORDS
from .load_data import iterate_records, load_annotations
from .redact import redact_text
from .span_utils import merge_and_resolve_overlaps


def _extract_entities(note_text: str, spans: list[dict]) -> list[dict]:
    """Extract entity text snippets from resolved spans."""
    entities: list[dict] = []
    text_len = len(note_text)

    for span in merge_and_resolve_overlaps(spans):
        begin = max(0, min(span["begin"], text_len))
        end = max(0, min(span["end"], text_len))
        if end <= begin:
            continue

        entities.append(
            {
                "begin": begin,
                "end": end,
                "type": span["type"],
                "text": note_text[begin:end],
            }
        )

    return entities


def main() -> None:
    """CLI to inspect sample entities and before/after redaction previews."""
    parser = argparse.ArgumentParser(description="Inspect sample entities and redaction output.")
    parser.add_argument(
        "--n_records",
        type=int,
        default=DEFAULT_SAMPLE_RECORDS,
        help="Number of records to inspect from the annotation file.",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Random seed for reproducible sample selection.",
    )
    args = parser.parse_args()

    rng = random.Random(args.seed)
    tokenizer = spacy.blank("en")

    df = load_annotations(ANNOTATIONS_CSV)
    records_iter = islice(iterate_records(df), args.n_records)

    collected_entities: list[tuple[str, dict]] = []
    preview_records: list[tuple[str, str, list[dict]]] = []

    for record_id, note_text, spans in tqdm(records_iter, total=args.n_records, desc="Inspecting"):
        if note_text is None:
            continue

        entities = _extract_entities(note_text, spans)
        for entity in entities:
            collected_entities.append((record_id, entity))

        preview_records.append((record_id, note_text, spans))

    print("\n=== Sample Extracted Entities (up to 5) ===")
    if not collected_entities:
        print("No entities found in sampled records.")
    else:
        sample_size = min(5, len(collected_entities))
        for record_id, entity in rng.sample(collected_entities, sample_size):
            print(
                f"record_id={record_id} | type={entity['type']} | "
                f"span=({entity['begin']},{entity['end']}) | text={entity['text']!r}"
            )

    print("\n=== Redaction Preview (2 notes) ===")
    if not preview_records:
        print("No notes available for preview.")
        return

    preview_size = min(2, len(preview_records))
    for idx, (record_id, note_text, spans) in enumerate(rng.sample(preview_records, preview_size), start=1):
        redacted = redact_text(note_text, spans)

        before_preview = note_text[:DEFAULT_PREVIEW_CHARS].replace("\n", "\\n")
        after_preview = redacted[:DEFAULT_PREVIEW_CHARS].replace("\n", "\\n")

        before_tokens = len(tokenizer(before_preview))
        after_tokens = len(tokenizer(after_preview))

        print(f"\n--- Preview {idx}: record_id={record_id} ---")
        print(f"Before tokens={before_tokens} | After tokens={after_tokens}")
        print(f"BEFORE: {before_preview}")
        print(f"AFTER : {after_preview}")


if __name__ == "__main__":
    main()
