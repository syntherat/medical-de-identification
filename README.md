# Clinical De-Identification (Span-Based PHI Redaction)

Minimal Python scaffold for loading span annotations, reconstructing entities, and producing redacted clinical notes.

## Project Structure

```text
clinical-deid/
  data/annotations/
    annotations.csv
  data/raw_notes/
  outputs/redacted_notes/
  src/
    __init__.py
    config.py
    load_data.py
    span_utils.py
    redact.py
    inspect_samples.py
  requirements.txt
  README.md
```

## Annotation Format

`data/annotations/annotations.csv` must include columns:

- `record_id` (string)
- `begin` (int)
- `length` (int)
- `type` (string)

Entity end offset is reconstructed as `end = begin + length`.

## Record ID to Filename Mapping

`record_id` values are normalized to note filenames with:

- Replace `|` with `_`
- Replace remaining non-alphanumeric characters with `_`
- Collapse repeated `_`
- Append `.txt`

Example: `17||||73||||` -> `17_73.txt`

Missing files are logged.

## Setup

Python 3.10+ is required.

```bash
pip install -r requirements.txt
```

## Run

Inspect sample entities and previews:

```bash
python -m src.inspect_samples
```

Generate redacted notes:

```bash
python -m src.redact
```

Optional args:

```bash
python -m src.inspect_samples --n_records 100 --seed 7
python -m src.redact --n_records 100 --annotations data/annotations/annotations.csv
```

## Overlap Resolution Rules

Spans are sorted by `begin`. If overlapping spans conflict:

1. Keep the longer span.
2. If equal length, keep the earlier span.
3. Skip the conflicting span.

Overlap decisions are logged.

## Redaction Format

Each PHI span is replaced with `[TYPE]`, preserving surrounding text/whitespace outside the span boundaries.

## Detailed Documentation

For a full walkthrough of architecture, data contracts, pipeline flow, and file-by-file code behavior, see:

- `docs/PIPELINE_AND_CODE_GUIDE.md`
# medical-de-identification
