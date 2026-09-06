import os

import pandas as pd


# ---------------------------------------------------------
# Build emitter sequences
# ---------------------------------------------------------

def build_emitter_sequences(
    df: pd.DataFrame,
    output_file: str
):
    """
    Build chronological pulse sequences for each emitter.

    Noise/unassigned pulses are excluded from the emitter
    sequence output.
    """

    result = df.copy()

    # -----------------------------------------------------
    # Remove unassigned pulses
    # -----------------------------------------------------

    result = result[
        result["emitter_id"] >= 0
    ].copy()

    if result.empty:

        print(
            "No valid emitter sequences found."
        )

        return result

    # -----------------------------------------------------
    # Chronological ordering
    # -----------------------------------------------------

    result = result.sort_values(
        [
            "emitter_id",
            "ToA"
        ]
    ).reset_index(drop=True)

    # -----------------------------------------------------
    # Sequence pulse index
    # -----------------------------------------------------

    result["sequence_pulse_index"] = (
        result
        .groupby("emitter_id")
        .cumcount()
    )

    # -----------------------------------------------------
    # Calculate within-emitter PRI
    # -----------------------------------------------------

    result["emitter_delta_toa"] = (
        result
        .groupby("emitter_id")["ToA"]
        .diff()
    )

    result["emitter_pri"] = (
        result["emitter_delta_toa"]
    )

    # -----------------------------------------------------
    # Sequence ID
    # -----------------------------------------------------

    result["sequence_id"] = (
        "E"
        + result["emitter_id"]
        .astype(int)
        .astype(str)
    )

    # -----------------------------------------------------
    # Save
    # -----------------------------------------------------

    os.makedirs(
        os.path.dirname(output_file),
        exist_ok=True
    )

    result.to_csv(
        output_file,
        index=False
    )

    # -----------------------------------------------------
    # Summary
    # -----------------------------------------------------

    print("\nEmitter sequence summary:")

    sequence_summary = (
        result
        .groupby(
            [
                "sequence_id",
                "emitter_id"
            ]
        )
        .agg(
            pulse_count=(
                "ToA",
                "size"
            ),
            start_toa=(
                "ToA",
                "min"
            ),
            end_toa=(
                "ToA",
                "max"
            ),
            mean_pri=(
                "emitter_pri",
                "mean"
            ),
            std_pri=(
                "emitter_pri",
                "std"
            ),
        )
        .reset_index()
    )

    print(
        sequence_summary.to_string(
            index=False
        )
    )

    print(
        f"\nSaved sequences: {output_file}"
    )

    return result