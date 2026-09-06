import pandas as pd


# =========================================================
# MEMBER 4 - EMITTER STATE ESTIMATION
# =========================================================


def classify_frequency_behavior(row):
    """
    Classify frequency behavior.
    """

    cv = row.get("frequency_cv")

    if pd.isna(cv):
        return "unknown"

    if cv < 0.001:
        return "stable"

    if cv < 0.01:
        return "slightly_variable"

    return "variable"


def classify_activity(pulse_count):
    """
    Classify emitter activity level.
    """

    if pd.isna(pulse_count):
        return "unknown"

    if pulse_count < 10:
        return "low"

    if pulse_count < 100:
        return "medium"

    return "high"


def classify_temporal_state(row):
    """
    Use the PRI structure detector as the primary
    temporal-state estimator.
    """

    structure = row.get(
        "pri_structure",
        "unknown"
    )

    if pd.isna(structure):
        return "unknown"

    structure = str(
        structure
    ).lower()

    if structure == "periodic":
        return "periodic"

    if structure == "jittered":
        return "jittered"

    if structure == "staggered":
        return "staggered"

    if structure == "agile":
        return "agile"

    return "unknown"


def classify_emitter_state(row):
    """
    Produce the final Member 4 emitter state.

    Temporal behavior is the primary state because PRI
    describes how the emitter behaves over time.
    """

    temporal_state = row.get(
        "temporal_state",
        "unknown"
    )

    if pd.isna(temporal_state):
        return "unknown"

    temporal_state = str(
        temporal_state
    ).lower()

    valid_states = {
        "periodic",
        "jittered",
        "staggered",
        "agile",
    }

    if temporal_state in valid_states:
        return temporal_state

    return "unknown"


def calculate_emitter_states(
    feature_df,
    pri_structure_df
):
    """
    Combine statistical emitter features with PRI
    structure features.

    Emitter IDs are discovered dynamically.
    """

    if feature_df.empty:
        raise ValueError(
            "feature_df is empty."
        )

    if pri_structure_df.empty:
        raise ValueError(
            "pri_structure_df is empty."
        )

    if "emitter_id" not in feature_df.columns:
        raise ValueError(
            "feature_df must contain 'emitter_id'."
        )

    if "emitter_id" not in pri_structure_df.columns:
        raise ValueError(
            "pri_structure_df must contain 'emitter_id'."
        )

    result = feature_df.copy()

    structure = pri_structure_df.copy()

    # -----------------------------------------------------
    # Keep one row per emitter
    # -----------------------------------------------------

    structure = structure.drop_duplicates(
        subset=["emitter_id"]
    )

    # -----------------------------------------------------
    # Merge PRI structure
    # -----------------------------------------------------

    structure_columns = [
        "emitter_id",
        "dominant_pri",
        "dominant_concentration",
        "mode_count",
        "pri_structure",
    ]

    structure_columns = [
        column
        for column in structure_columns
        if column in structure.columns
    ]

    result = result.merge(
        structure[
            structure_columns
        ],
        on="emitter_id",
        how="left",
        suffixes=("", "_structure")
    )

    # -----------------------------------------------------
    # Temporal state
    # -----------------------------------------------------

    result["temporal_state"] = result.apply(
        classify_temporal_state,
        axis=1
    )

    # -----------------------------------------------------
    # Frequency behavior
    # -----------------------------------------------------

    result["frequency_behavior"] = result.apply(
        classify_frequency_behavior,
        axis=1
    )

    # -----------------------------------------------------
    # Activity state
    # -----------------------------------------------------

    result["activity_state"] = result[
        "pulse_count"
    ].apply(
        classify_activity
    )

    # -----------------------------------------------------
    # FINAL EMITTER STATE
    # -----------------------------------------------------

    result["emitter_state"] = result.apply(
        classify_emitter_state,
        axis=1
    )

    return result