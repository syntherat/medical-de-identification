"""Configuration constants for the clinical de-identification pipeline."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
ANNOTATIONS_DIR = DATA_DIR / "annotations"
RAW_NOTES_DIR = DATA_DIR / "raw_notes"
OUTPUTS_DIR = PROJECT_ROOT / "outputs"
REDACTED_NOTES_DIR = OUTPUTS_DIR / "redacted_notes"

ANNOTATIONS_CSV = ANNOTATIONS_DIR / "annotations.csv"
NOTE_EXTENSIONS = (".txt", ".note", ".text")

DEFAULT_SAMPLE_RECORDS = 50
DEFAULT_PREVIEW_CHARS = 400


def ensure_output_dirs() -> None:
    """Create output directories if they do not already exist."""
    REDACTED_NOTES_DIR.mkdir(parents=True, exist_ok=True)
