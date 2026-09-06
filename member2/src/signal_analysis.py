import numpy as np
import pandas as pd

from .features import (
    standardize_columns,
    extract_emitter_features,
    extract_candidate_features
)


def confidence_score(row):
    """
    Estimate confidence in the extracted signal pattern.

    Score range: 0 to 1.
    """

    score = 0.0

    pulse_count = row.get(
        "pulse_count",
        0
    )

    frequency_std = row.get(
        "frequency_std_mhz",
        np.nan
    )

    pri_std = row.get(
        "pri_std",
        np.nan
    )

    # More pulses -> more reliable statistics
    if pulse_count >= 20:
        score += 0.40

    elif pulse_count >= 10:
        score += 0.30

    elif pulse_count >= 3:
        score += 0.20

    # Stable frequency
    if not np.isnan(frequency_std):

        if frequency_std <= 1:
            score += 0.30

        elif frequency_std <= 5:
            score += 0.20

        elif frequency_std <= 10:
            score += 0.10

    # Stable PRI
    if not np.isnan(pri_std):

        pri_mean = row.get(
            "pri_mean",
            np.nan
        )

        if (
            not np.isnan(pri_mean)
            and pri_mean != 0
        ):

            relative_jitter = (
                pri_std /
                abs(pri_mean)
            )

            if relative_jitter <= 0.02:
                score += 0.30

            elif relative_jitter <= 0.05:
                score += 0.20

            elif relative_jitter <= 0.10:
                score += 0.10

    return min(score, 1.0)


def build_member2_output(pdws):
    """
    Main Member 2 function.

    Input:
        Member 1 standardized PDWs.

    Output:
        Feature table for Member 3.
    """

    pdws = standardize_columns(
        pdws
    )

    has_labels = "label" in pdws.columns

    if has_labels:

        features = extract_emitter_features(
            pdws
        )

        features["candidate_key"] = (
            "label_"
            + features["emitter_id"]
            .astype(str)
        )

        features["candidate_id"] = (
            features["emitter_id"]
        )

        features["source"] = "labeled"

    else:

        features = extract_candidate_features(
            pdws
        )

        features["candidate_key"] = (
            "freqbin_"
            + features["candidate_id"]
            .astype(str)
        )

        features["source"] = "frequency_candidate"

    features["confidence"] = (
        features.apply(
            confidence_score,
            axis=1
        )
    )

    preferred_columns = [
        "candidate_key",
        "emitter_id",
        "candidate_id",

        "pulse_count",

        "frequency_mean_mhz",
        "frequency_std_mhz",
        "frequency_min_mhz",
        "frequency_max_mhz",
        "bandwidth_mhz",

        "pri_mean",
        "pri_std",
        "pri_min",
        "pri_max",

        "pw_mean_us",
        "pw_std",

        "aoa_mean_deg",
        "aoa_std_deg",

        "amplitude_mean",
        "amplitude_std",

        "snr_proxy_db",

        "toa_start",
        "toa_end",
        "observation_duration",

        "confidence",
        "source"
    ]

    available = [
        column
        for column in preferred_columns
        if column in features.columns
    ]

    return features[available]


def save_member2_output(
    pdws,
    output_path
):
    """
    Run Member 2 and save the feature table.
    """

    result = build_member2_output(
        pdws
    )

    result.to_csv(
        output_path,
        index=False
    )

    return result