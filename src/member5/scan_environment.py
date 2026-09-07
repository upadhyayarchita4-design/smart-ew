from pathlib import Path
import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = (
    PROJECT_ROOT
    / "outputs"
    / "member5"
    / "processed"
    / "threat_assessment.csv"
)

OUTPUT_FILE = (
    PROJECT_ROOT
    / "outputs"
    / "member5"
    / "processed"
    / "scan_environment.csv"
)


def load_threat_data():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Threat assessment not found:\n{INPUT_FILE}"
        )

    return pd.read_csv(INPUT_FILE)


def create_environment(df):
    result = df.copy()

    # -------------------------------------------------------
    # Normalize threat score
    # -------------------------------------------------------

    threat_score = pd.to_numeric(
        result["threat_score"],
        errors="coerce",
    ).fillna(0.0)

    # -------------------------------------------------------
    # Scan urgency
    #
    # High threat -> smaller scan interval
    # -------------------------------------------------------

    result["scan_urgency"] = threat_score.clip(
        0.0,
        1.0,
    )

    # -------------------------------------------------------
    # Suggested dwell time
    #
    # Higher threat -> more attention.
    # -------------------------------------------------------

    result["dwell_weight"] = (
        0.5 + threat_score
    )

    # -------------------------------------------------------
    # Priority
    # -------------------------------------------------------

    result["priority_score"] = (
        0.7 * threat_score
        + 0.3 * result["scan_urgency"]
    )

    # -------------------------------------------------------
    # Normalize priority
    # -------------------------------------------------------

    maximum = result["priority_score"].max()

    if maximum > 0:
        result["normalized_priority"] = (
            result["priority_score"] / maximum
        )
    else:
        result["normalized_priority"] = 0.0

    return result


def save_environment(df):
    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    df.to_csv(
        OUTPUT_FILE,
        index=False,
    )

    print(
        f"Saved scan environment:\n{OUTPUT_FILE}"
    )


def main():
    print("=" * 70)
    print("MEMBER 5 - SCAN ENVIRONMENT")
    print("=" * 70)

    df = load_threat_data()

    result = create_environment(df)

    save_environment(result)


if __name__ == "__main__":
    main()