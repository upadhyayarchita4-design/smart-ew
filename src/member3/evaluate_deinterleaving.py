import os
import pandas as pd
import numpy as np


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
    "member3",
    "processed",
    "deinterleaved_data.csv"
)


def main():

    df = pd.read_csv(INPUT_FILE)

    print("=" * 70)
    print("MEMBER 3 DEINTERLEAVING EVALUATION")
    print("=" * 70)

    # -----------------------------------------------------
    # Basic information
    # -----------------------------------------------------

    print("\nBASIC")
    print("-" * 70)

    print("Rows:", len(df))

    print(
        "Unique ground-truth labels:",
        df["Label"].nunique()
    )

    print(
        "Unique discovered emitters:",
        df.loc[
            df["emitter_id"] >= 0,
            "emitter_id"
        ].nunique()
    )

    # -----------------------------------------------------
    # Cluster purity
    # -----------------------------------------------------

    print("\nCLUSTER PURITY")
    print("-" * 70)

    valid = df[
        df["emitter_id"] >= 0
    ].copy()

    purity_rows = []

    for emitter_id, group in valid.groupby(
        "emitter_id"
    ):

        counts = (
            group["Label"]
            .value_counts()
        )

        dominant_label = counts.index[0]

        dominant_count = counts.iloc[0]

        total = len(group)

        purity = dominant_count / total

        purity_rows.append(
            {
                "emitter_id": emitter_id,
                "pulse_count": total,
                "dominant_label": dominant_label,
                "dominant_label_count": dominant_count,
                "purity": purity,
                "unique_labels": group["Label"].nunique(),
            }
        )

    purity_df = pd.DataFrame(
        purity_rows
    )

    purity_df = purity_df.sort_values(
        "purity"
    )

    print(
        purity_df.to_string(
            index=False
        )
    )

    print("\nAverage cluster purity:")

    print(
        round(
            purity_df["purity"].mean(),
            4
        )
    )

    print("\nWeighted cluster purity:")

    weighted_purity = (
        purity_df["dominant_label_count"].sum()
        / purity_df["pulse_count"].sum()
    )

    print(
        round(
            weighted_purity,
            4
        )
    )

    # -----------------------------------------------------
    # Most mixed clusters
    # -----------------------------------------------------

    print("\nMOST MIXED EMITTER GROUPS")
    print("-" * 70)

    mixed = purity_df.sort_values(
        [
            "unique_labels",
            "purity"
        ],
        ascending=[
            False,
            True
        ]
    )

    print(
        mixed.head(15).to_string(
            index=False
        )
    )

    # -----------------------------------------------------
    # Label fragmentation
    # -----------------------------------------------------

    print("\nLABEL FRAGMENTATION")
    print("-" * 70)

    fragmentation = (
        valid
        .groupby("Label")["emitter_id"]
        .nunique()
        .sort_values(
            ascending=False
        )
    )

    print(
        fragmentation.to_string()
    )

    # -----------------------------------------------------
    # PRI statistics
    # -----------------------------------------------------

    print("\nPRI STATISTICS")
    print("-" * 70)

    pri_rows = []

    for emitter_id, group in valid.groupby(
        "emitter_id"
    ):

        pri = (
            group
            .sort_values("ToA")["ToA"]
            .diff()
            .dropna()
        )

        pri = pri[
            np.isfinite(pri)
            & (pri > 0)
        ]

        if len(pri) == 0:
            continue

        pri_rows.append(
            {
                "emitter_id": emitter_id,
                "pulse_count": len(group),
                "median_pri": pri.median(),
                "mean_pri": pri.mean(),
                "std_pri": pri.std(),
                "min_pri": pri.min(),
                "max_pri": pri.max(),
            }
        )

    pri_df = pd.DataFrame(
        pri_rows
    )

    print(
        pri_df.to_string(
            index=False
        )
    )

    # -----------------------------------------------------
    # Save evaluation
    # -----------------------------------------------------

    output_file = os.path.join(
        PROJECT_ROOT,
        "outputs",
        "member3",
        "processed",
        "deinterleaving_evaluation.csv"
    )

    purity_df.to_csv(
        output_file,
        index=False
    )

    print(
        f"\nEvaluation saved to:\n{output_file}"
    )

    print("\n" + "=" * 70)
    print("EVALUATION COMPLETE")
    print("=" * 70)


if __name__ == "__main__":
    main()