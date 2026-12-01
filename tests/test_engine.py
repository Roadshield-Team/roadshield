"""Run:  python tests/test_engine.py     (or: pytest tests)"""
import sys, tempfile, warnings
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from risk_engine import calculate_risk, classify_series, results_to_csv, load_results, config as cfg
from risk_engine.mock_data import make_mock_features
from risk_engine.sensitivity import run_sensitivity


def row(**kw):
    base = dict(segment_id="T_001", road_name="t", road_type="trunk", segment_length_m=500,
                speed_limit_kmh=70, lanes=8, junction_density=30, crossing_density=0,
                uturn_access_density=30, population_density=100000,
                sidewalk_status="none", lighting_status="poor", land_use="commercial")
    base.update(kw)
    return base


def one(**kw):
    return calculate_risk(pd.DataFrame([row(**kw)])).iloc[0]


def test_weights_sum_to_one():
    assert abs(sum(cfg.WEIGHTS.values()) - 1.0) < 1e-9
    assert set(cfg.WEIGHTS) == set(cfg.FACTOR_COLUMNS)


def test_worst_case_is_100_and_high():
    r = one()
    assert r.risk_score == 100.0 and r.risk_level == "High" and r.data_coverage == 100.0
    assert r.data_warning is None


def test_best_case_is_low():
    r = one(road_type="service", speed_limit_kmh=30, lanes=2, junction_density=0, crossing_density=10,
            uturn_access_density=0, population_density=1000, sidewalk_status="both",
            lighting_status="good", land_use="vacant")
    assert r.risk_level == "Low" and r.risk_score < 10


def test_hand_calculation():
    # only speed (60 -> 0.75, w .12) and sidewalks (one_side -> 0.5, w .10) known
    r = calculate_risk(pd.DataFrame([{"segment_id": "H", "speed_limit_kmh": 60, "sidewalk_status": "one_side"}])).iloc[0]
    expected = 100 * (0.12 * 0.75 + 0.10 * 0.5) / (0.12 + 0.10)
    assert abs(r.risk_score - round(expected, 1)) < 1e-9
    assert abs(r.data_coverage - 22.0) < 1e-9


def test_missing_is_not_zero():
    unknown = one(lighting_status=None)
    good = one(lighting_status="good")
    assert unknown.data_coverage == 90.0 and unknown.coverage_level == "Good"
    assert unknown.factor_scores["lighting"] is None           # not 0.0
    assert unknown.risk_score > good.risk_score                 # unknown did not act like "good lighting"
    assert "street lighting" in unknown.data_warning
    assert unknown.score_lower_bound <= unknown.risk_score <= unknown.score_upper_bound


def test_unknown_string_is_missing():
    r = one(sidewalk_status="unknown", lighting_status="")
    assert r.factor_scores["sidewalks"] is None and r.factor_scores["lighting"] is None
    assert one(sidewalk_status="none").factor_scores["sidewalks"] == 1.0   # verified absence


def test_contributions_sum_to_score():
    res = calculate_risk(make_mock_features())
    for _, r in res[res.risk_level != "Not rated"].iterrows():
        assert abs(sum(v for v in r.factor_contributions.values() if v is not None) - r.risk_score) < 0.1


def test_all_missing_and_low_coverage_not_rated():
    df = pd.DataFrame([{"segment_id": "A"}, {"segment_id": "B", "speed_limit_kmh": 70}])
    res = calculate_risk(df)
    assert np.isnan(res.loc[0, "risk_score"]) and res.loc[0, "risk_level"] == "Not rated"
    assert res.loc[1, "risk_level"] == "Not rated" and res.loc[1, "data_coverage"] == 12.0
    assert res.loc[1, "recommendations"] == [] and "Not rated" in res.loc[1, "data_warning"]
    assert pd.isna(res.loc[1, "risk_rank"])


def test_same_features_same_score_across_corridors():
    df = pd.DataFrame([row(segment_id="MN_001"), row(segment_id="HG_001"), row(segment_id="GS_001")])
    assert calculate_risk(df).risk_score.nunique() == 1


def test_monotonic_in_junction_density():
    scores = [one(junction_density=j, lighting_status="partial").risk_score for j in [0, 5, 10, 20]]
    assert scores == sorted(scores)


def test_more_crossings_means_lower_score():
    assert one(crossing_density=0).risk_score > one(crossing_density=6).risk_score


def test_recommendations_only_for_known_data():
    r = one(lighting_status=None)
    joined = " ".join(r.recommendations)
    assert "Lighting" not in joined
    assert "pedestrian continuity" in joined and "crossing" in joined
    assert "(" in r.recommendations[0]                      # evidence attached


def test_thresholds():
    lv = classify_series([33.9, 34.0, 66.9, 67.0, np.nan], [100] * 5)
    assert list(lv) == ["Low", "Medium", "Medium", "High", "Not rated"]


def test_duplicate_ids_rejected():
    try:
        calculate_risk(pd.DataFrame([{"segment_id": "X"}, {"segment_id": "X"}]))
    except ValueError:
        return
    raise AssertionError("duplicate segment_id should raise")


def test_unrecognised_category_warns_and_is_unknown():
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        r = one(lighting_status="banana")
    assert r.factor_scores["lighting"] is None and any("Unrecognised" in str(x.message) for x in w)


def test_csv_roundtrip():
    res = calculate_risk(make_mock_features())
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "r.csv"
        results_to_csv(res, p)
        back = load_results(p)
    assert len(back) == len(res) and isinstance(back.loc[0, "factor_scores"], dict)
    assert list(back.segment_id) == list(res.segment_id)


def test_sensitivity_runs_and_is_reproducible():
    f = make_mock_features()
    a = run_sensitivity(f, n_runs=40)
    b = run_sensitivity(f, n_runs=40)
    assert a[1] == b[1] and 0.5 < a[1]["mean_spearman_rank_corr"] <= 1.0


if __name__ == "__main__":
    tests = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_")]
    failed = 0
    for name, fn in tests:
        try:
            fn(); print(f"PASS  {name}")
        except Exception as e:
            failed += 1; print(f"FAIL  {name}: {type(e).__name__}: {e}")
    print(f"\n{len(tests) - failed}/{len(tests)} passed")
    sys.exit(1 if failed else 0)
