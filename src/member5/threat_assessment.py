from pathlib import Path
import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = (
    PROJECT_ROOT
    / "outputs"
    / "member4"
    / "processed"
    / "emitter_state_summary.csv"
)

OUTPUT_DIR = (
    PROJECT_ROOT
    / "outputs"
    / "member5"
    / "processed"
)

OUTPUT_FILE = OUTPUT_DIR / "threat_assessment.csv"


def load_emitter_state(path=INPUT_FILE):
    if not path.exists():
        raise FileNotFoundError(
            f"Member 4 output not found:\n{path}"
        )

    df = pd.read_csv(path)

    if "emitter_id" not in df.columns:
        raise ValueError(
            "emitter_state_summary.csv must contain emitter_id"
        )

    return df


def min_max_normalize(series):
    series = pd.to_numeric(series, errors="coerce")

    minimum = series.min()
    maximum = series.max()

    if pd.isna(minimum) or pd.isna(maximum):
        return pd.Series(
            np.zeros(len(series)),
            index=series.index,
        )

    if maximum == minimum:
        return pd.Series(
            np.ones(len(series)),
            index=series.index,
        )

    return (series - minimum) / (maximum - minimum)


def calculate_threat(df):
    result = df.copy()

    # -------------------------------------------------------
    # Current PRI
    # -------------------------------------------------------

    if "current_pri" in result.columns:
        current_pri = pd.to_numeric(
            result["current_pri"],
            errors="coerce",
        )
    else:
        current_pri = pd.Series(
            np.nan,
            index=result.index,
        )

    # -------------------------------------------------------
    # Predicted PRI
    # -------------------------------------------------------

    if "predicted_pri" in result.columns:
        predicted_pri = pd.to_numeric(
            result["predicted_pri"],
            errors="coerce",
        )
    else:
        predicted_pri = current_pri.copy()

    predicted_pri = predicted_pri.fillna(current_pri)

    # -------------------------------------------------------
    # Confidence
    # -------------------------------------------------------

    if "state_confidence" in result.columns:
        confidence = pd.to_numeric(
            result["state_confidence"],
            errors="coerce",
        ).fillna(0.0)
    else:
        confidence = pd.Series(
            1.0,
            index=result.index,
        )

    confidence = confidence.clip(0.0, 1.0)

    # -------------------------------------------------------
    # PRI activity score
    #
    # Lower PRI means more frequent pulses.
    # -------------------------------------------------------

    pri_activity = 1.0 - min_max_normalize(
        predicted_pri
    )

    # -------------------------------------------------------
    # PRI change score
    # -------------------------------------------------------

    safe_current = current_pri.replace(0, np.nan)

    pri_change = (
        (predicted_pri - safe_current).abs()
        / safe_current.abs()
    )

    pri_change = (
        pri_change
        .replace([np.inf, -np.inf], np.nan)
        .fillna(0.0)
        .clip(0.0, 1.0)
    )

    # -------------------------------------------------------
    # Threat score
    # -------------------------------------------------------

    threat_score = (
        0.50 * pri_activity
        + 0.30 * pri_change
        + 0.20 * confidence
    )

    threat_score = threat_score.clip(0.0, 1.0)

    result["pri_activity_score"] = pri_activity
    result["pri_change_score"] = pri_change
    result["threat_score"] = threat_score

    # -------------------------------------------------------
    # Dynamic threat class
    # -------------------------------------------------------

    result["threat_level"] = pd.cut(
        threat_score,
        bins=[-np.inf, 0.33, 0.66, np.inf],
        labels=["LOW", "MEDIUM", "HIGH"],
    ).astype(str)

    return result


def save_threat_assessment(df):
    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    df.to_csv(
        OUTPUT_FILE,
        index=False,
    )

    print(
        f"Saved threat assessment:\n{OUTPUT_FILE}"
    )


def main():
    print("=" * 70)
    print("MEMBER 5 - THREAT ASSESSMENT")
    print("=" * 70)

    df = load_emitter_state()

    print(
        f"Discovered emitters: "
        f"{df['emitter_id'].nunique()}"
    )

    result = calculate_threat(df)

    save_threat_assessment(result)

    print("\nThreat distribution:")

    print(
        result["threat_level"]
        .value_counts()
        .to_string()
    )


if __name__ == "__main__":
    main()