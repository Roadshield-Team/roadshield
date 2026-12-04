import pandas as pd
from risk_engine import calculate_risk


GEOSPATIAL_WEIGHT = 0.60
HISTORICAL_WEIGHT = 0.40

FREQUENCY_WEIGHT = 0.60
SEVERITY_WEIGHT = 0.40

MIN_COVERAGE = 40
MIN_LENGTH_KM = 0.25


def normalize(values):
    maximum = values.max()

    if pd.isna(maximum) or maximum <= 0:
        return values * 0

    return values / maximum * 100


def calculate_hybrid_risk(features):

    features = features.copy()

    geospatial = calculate_risk(features)

    results = features[["segment_id"]].merge(
        geospatial,
        on="segment_id",
        validate="one_to_one"
    )

    required_columns = [
        "historical_crashes",
        "historical_near_misses",
        "reported_injuries",
        "reported_fatalities",
        "injury_records_available",
        "fatality_records_available",
        "segment_length_m"
    ]

    for column in required_columns:
        if column not in features.columns:
            raise ValueError(
                f"Missing required column: {column}"
            )

    historical = features[
        ["segment_id"] + required_columns
    ].copy()

    for column in required_columns:
        historical[column] = pd.to_numeric(
            historical[column],
            errors="coerce"
        )

    historical["length_km"] = (
        historical["segment_length_m"] / 1000
    )

    historical["assessment_length_km"] = (
        historical["length_km"]
        .where(historical["length_km"] > 0)
        .clip(lower=MIN_LENGTH_KM)
    )

    historical["weighted_incidents"] = (
        2 * historical["historical_crashes"]
        + historical["historical_near_misses"]
    )

    historical["frequency_index"] = (
        historical["weighted_incidents"]
        / historical["assessment_length_km"]
    )

    historical["weighted_severity"] = (
        historical["reported_injuries"]
        + 5 * historical["reported_fatalities"]
    )

    historical["severity_index"] = (
        historical["weighted_severity"]
        / historical["assessment_length_km"]
    )

    historical["frequency_score"] = normalize(
        historical["frequency_index"]
    )

    historical["severity_score"] = normalize(
        historical["severity_index"]
    )

    total_incidents = (
        historical["historical_crashes"]
        + historical["historical_near_misses"]
    )

    denominator = total_incidents.where(
        total_incidents > 0
    )

    injury_coverage = (
        historical["injury_records_available"]
        / denominator
    ).clip(0, 1)

    fatality_coverage = (
        historical["fatality_records_available"]
        / denominator
    ).clip(0, 1)

    historical["severity_coverage"] = (
        injury_coverage + 5 * fatality_coverage
    ) / 6

    historical["severity_coverage"] = (
        historical["severity_coverage"].fillna(0)
    )

    historical["frequency_coverage"] = (
        historical["frequency_score"]
        .notna()
        .astype(float)
    )

    historical["historical_coverage"] = (
        FREQUENCY_WEIGHT
        * historical["frequency_coverage"]
        + SEVERITY_WEIGHT
        * historical["severity_coverage"]
    )

    historical["historical_score"] = (
        FREQUENCY_WEIGHT
        * historical["frequency_score"].fillna(0)
        * historical["frequency_coverage"]
        + SEVERITY_WEIGHT
        * historical["severity_score"].fillna(0)
        * historical["severity_coverage"]
    ) / historical["historical_coverage"].where(
        historical["historical_coverage"] > 0
    )

    results = results.merge(
        historical[[
            "segment_id",
            "historical_score",
            "historical_coverage",
            "frequency_score",
            "severity_score",
            "severity_coverage"
        ]],
        on="segment_id",
        validate="one_to_one"
    )

    results["geospatial_score"] = (
        results["risk_score"]
    )

    results["geospatial_coverage"] = (
        results["data_coverage"]
    )

    geo_available = (
        GEOSPATIAL_WEIGHT
        * results["geospatial_coverage"] / 100
    )

    historical_available = (
        HISTORICAL_WEIGHT
        * results["historical_coverage"]
    )

    available_weight = (
        geo_available + historical_available
    )

    results["hybrid_coverage"] = (
        available_weight * 100
    ).round(2)

    results["hybrid_score"] = (
        results["geospatial_score"].fillna(0)
        * geo_available
        + results["historical_score"].fillna(0)
        * historical_available
    ) / available_weight.where(
        available_weight > 0
    )

    results["hybrid_score"] = (
        results["hybrid_score"].round(2)
    )

    def classify(row):

        if (
            row["hybrid_coverage"] < MIN_COVERAGE
            or pd.isna(row["hybrid_score"])
        ):
            return "Not rated"

        if row["hybrid_score"] >= 67:
            return "High"

        if row["hybrid_score"] >= 34:
            return "Medium"

        return "Low"

    results["hybrid_class"] = results.apply(
        classify,
        axis=1
    )

    results["hybrid_rank"] = (
        results["hybrid_score"]
        .where(results["hybrid_class"] != "Not rated")
        .rank(method="min", ascending=False)
        .astype("Int64")
    )

    results["historical_score"] = (
        results["historical_score"].round(2)
    )

    results["historical_coverage"] = (
        results["historical_coverage"] * 100
    ).round(2)

    return results