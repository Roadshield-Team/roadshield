
from pathlib import Path

import pandas as pd
import pytest

from risk_engine.hybrid import calculate_hybrid_risk


ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def features():
    roads = pd.read_csv(ROOT / "data" / "road_features.csv")
    history = pd.read_csv(ROOT / "data" / "historical_summary.csv")

    return roads.merge(
        history,
        on="segment_id",
        validate="one_to_one"
    )


def test_all_segments_processed(features):
    results = calculate_hybrid_risk(features)

    assert len(results) == len(features)
    assert results["segment_id"].is_unique


def test_scores_within_range(features):
    results = calculate_hybrid_risk(features)

    assert results["hybrid_score"].between(0, 100).all()


def test_coverage_within_range(features):
    results = calculate_hybrid_risk(features)

    assert results["hybrid_coverage"].between(0, 100).all()


def test_valid_classifications(features):
    results = calculate_hybrid_risk(features)

    valid = ["Low", "Medium", "High", "Not rated"]

    assert results["hybrid_class"].isin(valid).all()


def test_high_priority_threshold(features):
    results = calculate_hybrid_risk(features)

    high = results[results["hybrid_class"] == "High"]

    assert not high.empty
    assert (high["hybrid_score"] >= 67).all()


def test_highest_score_rank(features):
    results = calculate_hybrid_risk(features)

    highest = results.loc[results["hybrid_score"].idxmax()]

    assert highest["hybrid_rank"] == 1


def test_missing_severity_reduces_coverage(features):
    original = calculate_hybrid_risk(features)

    modified = features.copy()

    modified["injury_records_available"] = 0
    modified["fatality_records_available"] = 0

    updated = calculate_hybrid_risk(modified)

    assert (
        updated["hybrid_coverage"].mean()
        < original["hybrid_coverage"].mean()
    )


def test_severity_affects_assessment(features):
    original = calculate_hybrid_risk(features)

    modified = features.copy()

    modified["reported_fatalities"] = 0
    modified["reported_injuries"] = 0

    updated = calculate_hybrid_risk(modified)

    assert not original["hybrid_score"].equals(
        updated["hybrid_score"]
    )


def test_missing_required_column(features):
    modified = features.drop(columns=["reported_injuries"])

    with pytest.raises(ValueError):
        calculate_hybrid_risk(modified)
