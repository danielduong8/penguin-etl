"""Palmer Penguins ETL pipeline.

Extract a penguins CSV, transform it (deduplicate, validate, convert grams to kg,
summarize by species and island), and load the summary to a CSV file.
"""
import argparse
import logging
import time
from pathlib import Path

import pandas as pd

REQUIRED_COLUMNS = ["species", "island", "body_mass_g"]
OUTPUT_FILENAME = "penguin_summary.csv"

logger = logging.getLogger(__name__)


def extract(path):
    """Read the input CSV and verify that the required columns exist."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Input file not found: {path}")
    df = pd.read_csv(path)
    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing:
        raise ValueError(f"Input is missing required columns: {missing}")
    return df


def transform(df):
    """Clean the data and return (summary DataFrame, metrics dict)."""
    rows_read = len(df)

    # Transformation 1: remove exact duplicate rows.
    df = df.drop_duplicates().copy()
    duplicates_removed = rows_read - len(df)

    # Transformation 2: coerce mass to numeric and reject invalid records.
    df["body_mass_g"] = pd.to_numeric(df["body_mass_g"], errors="coerce")
    is_valid = (
        df["body_mass_g"].notna()
        & (df["body_mass_g"] > 0)
        & df["species"].notna()
        & df["island"].notna()
    )
    rows_rejected = int((~is_valid).sum())
    df = df[is_valid].copy()

    # Transformation 3: convert grams to kilograms.
    df["body_mass_kg"] = df["body_mass_g"] / 1000

    # Transformation 4: summarize by species and island.
    summary = (
        df.groupby(["species", "island"], as_index=False)
        .agg(
            penguin_count=("body_mass_kg", "size"),
            avg_body_mass_kg=("body_mass_kg", "mean"),
        )
    )
    summary["avg_body_mass_kg"] = summary["avg_body_mass_kg"].round(2)
    summary = summary.sort_values(["species", "island"]).reset_index(drop=True)

    metrics = {
        "rows_read": rows_read,
        "duplicates_removed": duplicates_removed,
        "rows_rejected": rows_rejected,
        "rows_written": len(summary),
    }
    return summary, metrics


def load(summary, output_dir):
    """Write the summary to <output_dir>/penguin_summary.csv and return the path."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    out_path = output_dir / OUTPUT_FILENAME
    summary.to_csv(out_path, index=False)
    return out_path


def run_pipeline(input_path, output_dir):
    """Run extract -> transform -> load and return run metrics."""
    start = time.perf_counter()
    df = extract(input_path)
    summary, metrics = transform(df)
    out_path = load(summary, output_dir)
    metrics["elapsed_seconds"] = round(time.perf_counter() - start, 3)
    metrics["output_path"] = str(out_path)
    return metrics


def main():
    parser = argparse.ArgumentParser(description="Penguin ETL pipeline")
    parser.add_argument("--input", default="data/penguins_sample.csv")
    parser.add_argument("--output-dir", default="output")
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    metrics = run_pipeline(args.input, args.output_dir)
    logger.info("Run complete: %s", metrics)


if __name__ == "__main__":
    main()