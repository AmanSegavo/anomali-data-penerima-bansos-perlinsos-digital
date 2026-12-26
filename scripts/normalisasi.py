"""Backward-compatible local entry point for the modular BPS ETL pipeline."""
from pathlib import Path
import sys

PROJECT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_DIR / "src"))

from perlinsos.pipeline import run_pipeline_locally  # noqa: E402


if __name__ == "__main__":
    results = run_pipeline_locally()
    for output_type, output_path in results.items():
        print(f"{output_type}: {output_path}")
