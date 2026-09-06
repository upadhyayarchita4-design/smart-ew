import os
import pandas as pd

from .temporal_features import (
    validate_input,
    sort_by_toa,
    calculate_temporal_features,
    robust_pri_statistics,
)

from .clustering import (
    temporal_track_association,
    temporal_refinement,
)


def deinterleave(input_file: str, output_file: str):

    print("=" * 70)
    print("SMART EW - MEMBER 3")
    print("TEMPORAL DEINTERLEAVING")
    print("=" * 70)

    print(f"Reading: {input_file}")

    df = pd.read_csv(input_file)

    print(f"Input PDWs: {len(df):,}")

    # -----------------------------------------------------
    # Validate input
    # -----------------------------------------------------

    validate_input(df)

    # -----------------------------------------------------
    # Sort chronologically
    # -----------------------------------------------------

    df = sort_by_toa(df)

    df["pulse_index"] = range(len(df))

    # -----------------------------------------------------
    # Calculate temporal features
    # -----------------------------------------------------

    df = calculate_temporal_features(df)

    pri_stats = robust_pri_statistics(
        df["delta_toa"]
    )

    print("\nGLOBAL TEMPORAL STATISTICS")
    print("-" * 70)

    print(f"Median ΔToA : {pri_stats['median']}")
    print(f"MAD ΔToA    : {pri_stats['mad']}")
    print(f"Lower bound : {pri_stats['lower']}")
    print(f"Upper bound : {pri_stats['upper']}")

    # -----------------------------------------------------
    # Temporal emitter association
    # -----------------------------------------------------

    print("\nRunning temporal emitter association...")

    associated, tracks, scales = temporal_track_association(df)

    emitter_count = associated["cluster_id"].nunique()

    print(
        f"Discovered emitter tracks: {emitter_count}"
    )

    # -----------------------------------------------------
    # Temporal refinement
    # -----------------------------------------------------

    print("\nApplying temporal consistency...")

    refined = temporal_refinement(
        associated
    )

    refined["emitter_id"] = (
        refined["cluster_id"]
    )

    # -----------------------------------------------------
    # Final chronological ordering
    # -----------------------------------------------------

    refined = refined.sort_values(
        "ToA",
        kind="mergesort"
    ).reset_index(drop=True)

    refined["pulse_index"] = range(
        len(refined)
    )

    # -----------------------------------------------------
    # Save output
    # -----------------------------------------------------

    output_directory = os.path.dirname(
        output_file
    )

    if output_directory:
        os.makedirs(
            output_directory,
            exist_ok=True
        )

    refined.to_csv(
        output_file,
        index=False
    )

    # -----------------------------------------------------
    # Final summary
    # -----------------------------------------------------

    print("\n")
    print("=" * 70)
    print("MEMBER 3 DEINTERLEAVING COMPLETE")
    print("=" * 70)

    print(
        f"Output PDWs    : {len(refined):,}"
    )

    print(
        f"Emitter groups : {refined['emitter_id'].nunique()}"
    )

    print(
        f"Saved          : {output_file}"
    )

    print("=" * 70)

    return refined