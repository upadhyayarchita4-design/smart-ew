import numpy as np
import pandas as pd


REQUIRED_COLUMNS = [
    "ToA",
    "Frequency",
    "PulseWidth",
    "AoA",
    "Amplitude",
]


def validate_input(df: pd.DataFrame) -> None:
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]

    if missing:
        raise ValueError(f"Missing required columns: {missing}")


def sort_by_toa(df: pd.DataFrame) -> pd.DataFrame:
    result = df.copy()

    result["ToA"] = pd.to_numeric(result["ToA"], errors="coerce")

    result = result.dropna(subset=["ToA"])

    result = result.sort_values(
        "ToA",
        kind="mergesort"
    ).reset_index(drop=True)

    return result


def calculate_temporal_features(df: pd.DataFrame) -> pd.DataFrame:
    result = df.copy()

    result["delta_toa"] = result["ToA"].diff()

    result["local_pri"] = result["delta_toa"]

    result["log_delta_toa"] = np.log1p(
        result["delta_toa"].clip(lower=0)
    )

    if len(result) > 1:
        result["temporal_rank"] = (
            np.arange(len(result)) / (len(result) - 1)
        )
    else:
        result["temporal_rank"] = 0.0

    return result


def robust_pri_statistics(pri_values):
    pri = pd.Series(pri_values, dtype=float)

    pri = pri.replace(
        [np.inf, -np.inf],
        np.nan
    ).dropna()

    pri = pri[pri > 0]

    if len(pri) == 0:
        return {
            "median": np.nan,
            "mad": np.nan,
            "lower": np.nan,
            "upper": np.nan,
        }

    median = float(pri.median())

    mad = float(
        np.median(
            np.abs(pri - median)
        )
    )

    lower = float(
        max(
            pri.min(),
            median - 3.0 * max(mad, 1e-9)
        )
    )

    upper = float(
        median + 3.0 * max(mad, 1e-9)
    )

    return {
        "median": median,
        "mad": mad,
        "lower": lower,
        "upper": upper,
    }


def temporal_similarity(delta_a, delta_b):
    if (
        not np.isfinite(delta_a)
        or not np.isfinite(delta_b)
        or delta_a <= 0
        or delta_b <= 0
    ):
        return 0.0

    ratio = max(delta_a, delta_b) / min(delta_a, delta_b)

    return float(
        np.clip(1.0 / ratio, 0.0, 1.0)
    )