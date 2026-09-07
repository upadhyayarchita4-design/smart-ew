from pathlib import Path
import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = (
    PROJECT_ROOT
    / "outputs"
    / "member5"
    / "processed"
    / "scan_environment.csv"
)

OUTPUT_FILE = (
    PROJECT_ROOT
    / "outputs"
    / "member5"
    / "processed"
    / "scan_strategy.csv"
)


def load_environment():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Scan environment not found:\n{INPUT_FILE}"
        )

    return pd.read_csv(INPUT_FILE)


def generate_strategy(df):
    result = df.copy()

    # -------------------------------------------------------
    # Highest priority gets scanned first.
    # -------------------------------------------------------

    result = result.sort_values(
        "normalized_priority",
        ascending=False,
    ).reset_index(drop=True)

    # -------------------------------------------------------
    # Dynamic scan order.
    # -------------------------------------------------------

    result["scan_order"] = (
        np.arange(len(result)) + 1
    )

    # -------------------------------------------------------
    # Convert priority into scan allocation.
    # -------------------------------------------------------

    result["scan_allocation"] = (
        result["normalized_priority"]
        / result["normalized_priority"].sum()
        if result["normalized_priority"].sum() > 0
        else 1.0 / max(len(result), 1)
    )

    # -------------------------------------------------------
    # Dynamic scan action.
    # -------------------------------------------------------

    result["scan_action"] = np.select(
        [
            result["threat_level"] == "HIGH",
            result["threat_level"] == "MEDIUM",
        ],
        [
            "IMMEDIATE_SCAN",
            "PRIORITY_SCAN",
        ],
        default="NORMAL_SCAN",
    )

    # -------------------------------------------------------
    # Estimated scan interval.
    #
    # High priority -> shorter interval.
    # -------------------------------------------------------

    result["recommended_scan_interval"] = (
        1000
        - 800 * result["normalized_priority"]
    ).clip(
        lower=100,
        upper=1000,
    )

    return result


def save_strategy(df):
    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    df.to_csv(
        OUTPUT_FILE,
        index=False,
    )

    print(
        f"Saved scan strategy:\n{OUTPUT_FILE}"
    )


def main():
    print("=" * 70)
    print("MEMBER 5 - INTELLIGENT SCAN STRATEGY")
    print("=" * 70)

    df = load_environment()

    result = generate_strategy(df)

    save_strategy(result)

    print("\nRecommended scan order:")

    display_columns = [
        "scan_order",
        "emitter_id",
        "threat_level",
        "threat_score",
        "predicted_pri",
        "scan_action",
        "recommended_scan_interval",
    ]

    available = [
        column
        for column in display_columns
        if column in result.columns
    ]

    print(
        result[available]
        .head(15)
        .to_string(index=False)
    )


if __name__ == "__main__":
    main()