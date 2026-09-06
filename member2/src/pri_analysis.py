import numpy as np
import pandas as pd


def pri_series(toa_values):
    """
    Calculate PRI from consecutive ToA values.
    """

    toa = np.asarray(
        toa_values,
        dtype=float
    )

    toa = np.sort(toa)

    if len(toa) < 2:
        return np.array([])

    return np.diff(toa)


def summarize_pri(toa_values, tolerance=0.02):
    """
    Generate PRI statistics and jitter.
    """

    pri = pri_series(toa_values)

    if len(pri) == 0:
        return {
            "pri_mean": np.nan,
            "pri_std": np.nan,
            "pri_median": np.nan,
            "pri_min": np.nan,
            "pri_max": np.nan,
            "pri_count": 0,
            "pri_jitter": np.nan
        }

    mean_pri = np.mean(pri)

    if mean_pri == 0:
        jitter = np.nan
    else:
        jitter = np.std(pri) / abs(mean_pri)

    return {
        "pri_mean": mean_pri,
        "pri_std": np.std(pri),
        "pri_median": np.median(pri),
        "pri_min": np.min(pri),
        "pri_max": np.max(pri),
        "pri_count": len(pri),
        "pri_jitter": jitter
    }


def add_pri_features(
    df,
    label_col="label",
    toa_col="toa"
):
    """
    Add PRI statistics for every label.
    """

    output = []

    for emitter_id, group in df.groupby(
        label_col
    ):

        features = summarize_pri(
            group[toa_col].values
        )

        features["emitter_id"] = emitter_id

        output.append(features)

    return pd.DataFrame(output)