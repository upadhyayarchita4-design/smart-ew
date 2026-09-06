import pandas as pd


def calculate_confidence(df):

    if df.empty:
        raise ValueError(
            "Input DataFrame is empty."
        )

    result = df.copy()

    scores = []

    for _, row in result.iterrows():

        score = 0.0

        # -------------------------------------------------
        # Observation quantity
        # -------------------------------------------------

        pulse_count = row["pulse_count"]

        if pulse_count >= 100:
            score += 0.25

        elif pulse_count >= 30:
            score += 0.20

        elif pulse_count >= 10:
            score += 0.10

        # -------------------------------------------------
        # Temporal information
        # -------------------------------------------------

        if pd.notna(row["pri_median"]):
            score += 0.20

        if pd.notna(row["pri_robust_cv"]):
            score += 0.20

        # -------------------------------------------------
        # Signal information
        # -------------------------------------------------

        if pd.notna(row["frequency_mean"]):
            score += 0.10

        if pd.notna(row["aoa_mean"]):
            score += 0.10

        # -------------------------------------------------
        # Penalize insufficient observations
        # -------------------------------------------------

        if pulse_count < 5:
            score *= 0.60

        # -------------------------------------------------
        # Penalize extreme temporal uncertainty
        # -------------------------------------------------

        if (
            pd.notna(row["pri_outlier_ratio"])
            and row["pri_outlier_ratio"] > 0.25
        ):
            score *= 0.90

        scores.append(
            min(score, 1.0)
        )

    result["state_confidence"] = scores

    return result