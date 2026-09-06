from pathlib import Path

import pandas as pd

from state_features import calculate_emitter_features
from emitter_state import calculate_emitter_states
from confidence import calculate_confidence
from pri_structure import calculate_pri_structure_features


# =========================================================
# PATHS
# =========================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = (
    PROJECT_ROOT
    / "outputs"
    / "member3"
    / "processed"
    / "emitter_sequences.csv"
)

OUTPUT_DIR = (
    PROJECT_ROOT
    / "outputs"
    / "member4"
    / "processed"
)

STATE_OUTPUT = (
    OUTPUT_DIR
    / "emitter_state.csv"
)

SUMMARY_OUTPUT = (
    OUTPUT_DIR
    / "emitter_state_summary.csv"
)


# =========================================================
# MAIN
# =========================================================

def main():

    print()
    print("=" * 60)
    print("SMART EW - MEMBER 4")
    print("EMITTER STATE ESTIMATION")
    print("=" * 60)

    # -----------------------------------------------------
    # Check input
    # -----------------------------------------------------

    if not INPUT_FILE.exists():

        raise FileNotFoundError(
            f"Member 3 output not found:\n"
            f"{INPUT_FILE}"
        )

    # -----------------------------------------------------
    # Load Member 3 output
    # -----------------------------------------------------

    df = pd.read_csv(
        INPUT_FILE
    )

    print(
        f"\nInput rows: {len(df)}"
    )

    print(
        f"Unique emitters: "
        f"{df['emitter_id'].nunique()}"
    )

    if "sequence_id" in df.columns:

        print(
            f"Unique sequences: "
            f"{df['sequence_id'].nunique()}"
        )

    # -----------------------------------------------------
    # Calculate statistical features
    # -----------------------------------------------------

    print(
        "\nCalculating robust emitter features..."
    )

    feature_df = calculate_emitter_features(
    df
)

    # -----------------------------------------------------
    # Calculate PRI structure
    # -----------------------------------------------------

    print(
        "Detecting PRI temporal structure..."
    )

    pri_structure_df = (
        calculate_pri_structure_features(
            df
        )
    )

    # -----------------------------------------------------
    # Estimate emitter states
    # -----------------------------------------------------

    print(
        "Estimating emitter states..."
    )

    state_df = calculate_emitter_states(
        feature_df,
        pri_structure_df
    )

    # -----------------------------------------------------
    # Calculate confidence
    # -----------------------------------------------------

    print(
        "Calculating state confidence..."
    )

    state_df = calculate_confidence(
        state_df
    )

    # -----------------------------------------------------
    # Create output directory
    # -----------------------------------------------------

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    # -----------------------------------------------------
    # Save detailed output
    # -----------------------------------------------------

    state_df.to_csv(
        STATE_OUTPUT,
        index=False
    )

    # -----------------------------------------------------
    # Create summary
    # -----------------------------------------------------

    summary_columns = [
        "emitter_id",
        "pulse_count",
        "dominant_pri",
        "dominant_concentration",
        "mode_count",
        "pri_robust_cv",
        "pri_structure",
        "temporal_state",
        "frequency_behavior",
        "activity_state",
        "emitter_state",
        "state_confidence",
    ]

    available_columns = [
        column
        for column in summary_columns
        if column in state_df.columns
    ]

    summary_df = state_df[
        available_columns
    ].copy()

    summary_df.to_csv(
        SUMMARY_OUTPUT,
        index=False
    )

    # -----------------------------------------------------
    # PRI structure distribution
    # -----------------------------------------------------

    print(
        "\nPRI structure distribution:"
    )

    print(
        state_df[
            "pri_structure"
        ]
        .value_counts()
        .to_string()
    )

    # -----------------------------------------------------
    # Temporal state distribution
    # -----------------------------------------------------

    print(
        "\nTemporal state distribution:"
    )

    print(
        state_df[
            "temporal_state"
        ]
        .value_counts()
        .to_string()
    )

    # -----------------------------------------------------
    # Activity distribution
    # -----------------------------------------------------

    print(
        "\nActivity distribution:"
    )

    print(
        state_df[
            "activity_state"
        ]
        .value_counts()
        .to_string()
    )

    # -----------------------------------------------------
    # Preview
    # -----------------------------------------------------

    preview_columns = [
        "emitter_id",
        "pulse_count",
        "dominant_pri",
        "dominant_concentration",
        "mode_count",
        "pri_robust_cv",
        "pri_structure",
        "temporal_state",
        "activity_state",
        "state_confidence",
    ]

    preview_columns = [
        column
        for column in preview_columns
        if column in state_df.columns
    ]

    print(
        "\nEmitter state preview:"
    )

    print(
        state_df[
            preview_columns
        ].to_string(
            index=False
        )
    )

    # -----------------------------------------------------
    # Output locations
    # -----------------------------------------------------

    print(
        f"\nSaved detailed states:"
        f"\n{STATE_OUTPUT}"
    )

    print(
        f"\nSaved summary:"
        f"\n{SUMMARY_OUTPUT}"
    )

    print(
        "\nMember 4 completed successfully."
    )


# =========================================================
# ENTRY POINT
# =========================================================

if __name__ == "__main__":
    main()