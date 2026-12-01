from pathlib import Path

import pandas as pd
import pytest

from etl_pipeline.pipeline import extract, load, run_pipeline, transform

ROOT = Path(__file__).resolve().parent.parent


# ---- Extraction ----
def test_extract_reads_expected_records_and_fields(tmp_path):
    f = tmp_path / "in.csv"
    f.write_text("species,island,body_mass_g\nAdelie,Dream,3000\nGentoo,Biscoe,5000\n")
    df = extract(f)
    assert list(df.columns) == ["species", "island", "body_mass_g"]
    assert len(df) == 2
    assert df.loc[0, "species"] == "Adelie"
    assert df.loc[1, "body_mass_g"] == 5000


def test_extract_missing_column_raises_clear_error(tmp_path):
    f = tmp_path / "bad.csv"
    f.write_text("species,island\nAdelie,Dream\n")
    with pytest.raises(ValueError, match="missing required columns"):
        extract(f)


# ---- Transformation ----
def test_transform_converts_grams_to_kg_and_averages():
    df = pd.DataFrame({"species": ["Adelie", "Adelie"],
                       "island": ["Dream", "Dream"],
                       "body_mass_g": [3000, 4000]})
    summary, _ = transform(df)
    assert summary.loc[0, "avg_body_mass_kg"] == 3.5
    assert summary.loc[0, "penguin_count"] == 2


def test_transform_removes_exact_duplicates():
    row = {"species": "Adelie", "island": "Dream", "body_mass_g": 3000}
    df = pd.DataFrame([row, row])
    summary, metrics = transform(df)
    assert metrics["duplicates_removed"] == 1
    assert summary.loc[0, "penguin_count"] == 1


# ---- Invalid or missing data ----
def test_transform_rejects_missing_and_negative_mass():
    df = pd.DataFrame({"species": ["Adelie", "Adelie", "Adelie"],
                       "island": ["Dream", "Dream", "Dream"],
                       "body_mass_g": [3000, None, -500]})
    summary, metrics = transform(df)
    assert metrics["rows_rejected"] == 2
    assert summary.loc[0, "penguin_count"] == 1
    assert summary.loc[0, "avg_body_mass_kg"] == 3.0


# ---- Loading ----
def test_load_saves_expected_fields_and_values(tmp_path):
    summary = pd.DataFrame({"species": ["Adelie"], "island": ["Dream"],
                            "penguin_count": [2], "avg_body_mass_kg": [3.5]})
    path = load(summary, tmp_path / "out")
    saved = pd.read_csv(path)
    assert list(saved.columns) == ["species", "island", "penguin_count", "avg_body_mass_kg"]
    assert saved.loc[0, "avg_body_mass_kg"] == 3.5


# ---- Complete pipeline ----
def test_complete_pipeline_matches_expected_output(tmp_path):
    metrics = run_pipeline(ROOT / "data" / "penguins_sample.csv", tmp_path)
    actual = pd.read_csv(tmp_path / "penguin_summary.csv")
    expected = pd.read_csv(ROOT / "expected_output" / "penguin_summary.csv")
    pd.testing.assert_frame_equal(actual, expected)
    assert metrics["rows_read"] == 11
    assert metrics["duplicates_removed"] == 1
    assert metrics["rows_rejected"] == 2