import os
import pandas as pd


PROJECT_ROOT = os.path.abspath(
    os.path.join(
        os.path.dirname(__file__),
        "..",
        ".."
    )
)

INPUT_FILE = os.path.join(
    PROJECT_ROOT,
    "outputs",
    "member1",
    "processed",
    "cleaned_data.csv"
)

DEINTERLEAVED_FILE = os.path.join(
    PROJECT_ROOT,
    "outputs",
    "member3",
    "processed",
    "deinterleaved_data.csv"
)

SEQUENCE_FILE = os.path.join(
    PROJECT_ROOT,
    "outputs",
    "member3",
    "processed",
    "emitter_sequences.csv"
)


def main():

    original = pd.read_csv(INPUT_FILE)
    deinterleaved = pd.read_csv(DEINTERLEAVED_FILE)
    sequences = pd.read_csv(SEQUENCE_FILE)

    print("=" * 70)
    print("MEMBER 3 OUTPUT CHECK")
    print("=" * 70)

    print("\nROW COUNTS")
    print("-" * 70)

    print(
        f"Member 1 cleaned data : {len(original):,}"
    )

    print(
        f"Deinterleaved data    : {len(deinterleaved):,}"
    )

    print(
        f"Emitter sequences     : {len(sequences):,}"
    )

    print("\nROW CONSERVATION")
    print("-" * 70)

    print(
        "Member 1 -> Deinterleaved:",
        len(original) == len(deinterleaved)
    )

    print("\nCLUSTER INFORMATION")
    print("-" * 70)

    print(
        "Initial clusters:",
        deinterleaved["initial_cluster_id"]
        .loc[
            deinterleaved["initial_cluster_id"] >= 0
        ]
        .nunique()
    )

    print(
        "Final emitters:",
        deinterleaved["emitter_id"]
        .loc[
            deinterleaved["emitter_id"] >= 0
        ]
        .nunique()
    )

    print(
        "Unassigned pulses:",
        (
            deinterleaved["emitter_id"] == -1
        ).sum()
    )

    print("\nSEQUENCE INFORMATION")
    print("-" * 70)

    print(
        "Unique sequences:",
        sequences["sequence_id"].nunique()
    )

    print(
        "Sequence rows:",
        len(sequences)
    )

    print("\nTOA ORDER")
    print("-" * 70)

    toa_sorted = (
        deinterleaved["ToA"]
        .is_monotonic_increasing
    )

    print(
        "Global ToA chronological:",
        toa_sorted
    )

    print("\nPER-EMITTER ORDER")
    print("-" * 70)

    all_ordered = True

    for emitter_id, group in sequences.groupby(
        "emitter_id"
    ):

        ordered = (
            group["ToA"]
            .is_monotonic_increasing
        )

        if not ordered:
            all_ordered = False

            print(
                f"Emitter {emitter_id}: FAIL"
            )

    print(
        "All emitter sequences ordered:",
        all_ordered
    )

    print("\nSEQUENCE SIZES")
    print("-" * 70)

    print(
        sequences
        .groupby("sequence_id")
        .size()
        .sort_values()
        .to_string()
    )

    print("\n" + "=" * 70)
    print("CHECK COMPLETE")
    print("=" * 70)


if __name__ == "__main__":
    main()