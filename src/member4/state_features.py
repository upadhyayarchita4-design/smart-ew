import numpy as np
import pandas as pd


# ---------------------------------------------------------
# Required columns from Member 3
# ---------------------------------------------------------

REQUIRED_COLUMNS = [
    "emitter_id",
    "sequence_id",
    "ToA",
    "Frequency",
    "PulseWidth",
    "AoA",
    "Amplitude",
    "emitter_delta_toa",
    "emitter_pri",
]


# ---------------------------------------------------------
# Safe statistical functions
# ---------------------------------------------------------

def safe_mean(series):
    values = pd.to_numeric(series, errors="coerce").dropna()

    if values.empty:
        return np.nan

    return float(values.mean())


def safe_std(series):
    values = pd.to_numeric(series, errors="coerce").dropna()

    if len(values) < 2:
        return 0.0

    return float(values.std())


def safe_median(series):
    values = pd.to_numeric(series, errors="coerce").dropna()

    if values.empty:
        return np.nan

    return float(values.median())


def safe_mad(series):
    """
    Median Absolute Deviation.

    This is more robust than standard deviation because
    extreme PRI values have less influence.
    """

    values = pd.to_numeric(series, errors="coerce").dropna()

    if values.empty:
        return np.nan

    median = values.median()

    mad = np.median(
        np.abs(values - median)
    )

    return float(mad)


def safe_iqr(series):
    """
    Interquartile range = Q3 - Q1.
    """

    values = pd.to_numeric(series, errors="coerce").dropna()

    if values.empty:
        return np.nan

    q1 = values.quantile(0.25)
    q3 = values.quantile(0.75)

    return float(q3 - q1)


def safe_percentile(series, percentile):
    values = pd.to_numeric(series, errors="coerce").dropna()

    if values.empty:
        return np.nan

    return float(np.percentile(values, percentile))


# ---------------------------------------------------------
# Robust coefficient of variation
# ---------------------------------------------------------

def robust_cv(median_value, mad_value):
    """
    Robust CV based on median and MAD.

    The constant 1.4826 converts MAD approximately to
    the standard deviation scale for a normal distribution.
    """

    if (
        pd.isna(median_value)
        or pd.isna(mad_value)
        or median_value == 0
    ):
        return np.nan

    robust_std = 1.4826 * mad_value

    return float(
        robust_std / abs(median_value)
    )


# ---------------------------------------------------------
# Outlier ratio
# ---------------------------------------------------------

def calculate_outlier_ratio(values):
    """
    Detect unusually large PRI gaps using the IQR rule.

    Values above Q3 + 1.5*IQR are treated as outliers.
    """

    values = pd.to_numeric(values, errors="coerce").dropna()

    if len(values) < 4:
        return 0.0

    q1 = values.quantile(0.25)
    q3 = values.quantile(0.75)

    iqr = q3 - q1

    if iqr == 0:
        return 0.0

    upper_limit = q3 + 1.5 * iqr

    outliers = values > upper_limit

    return float(outliers.mean())


# ---------------------------------------------------------
# Main feature calculation
# ---------------------------------------------------------

def calculate_emitter_features(df):

    if df.empty:
        raise ValueError("Input DataFrame is empty.")

    missing = [
        column
        for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if missing:
        raise ValueError(
            f"Missing required columns: {missing}"
        )

    working = df.copy()

    # -----------------------------------------------------
    # Convert numerical fields safely
    # -----------------------------------------------------

    numeric_columns = [
        "ToA",
        "Frequency",
        "PulseWidth",
        "AoA",
        "Amplitude",
        "emitter_delta_toa",
        "emitter_pri",
    ]

    for column in numeric_columns:

        working[column] = pd.to_numeric(
            working[column],
            errors="coerce"
        )

    # -----------------------------------------------------
    # Remove rows without emitter identity
    # -----------------------------------------------------

    working = working.dropna(
        subset=["emitter_id"]
    )

    if working.empty:
        raise ValueError(
            "No valid emitter observations found."
        )

    # -----------------------------------------------------
    # Group dynamically by discovered emitter and sequence
    # -----------------------------------------------------

    grouped = working.groupby(
        ["emitter_id", "sequence_id"],
        sort=True
    )

    records = []

    for (emitter_id, sequence_id), group in grouped:

        group = group.sort_values(
            "ToA",
            kind="stable"
        )

        # -------------------------------------------------
        # Basic observation information
        # -------------------------------------------------

        pulse_count = len(group)

        start_toa = group["ToA"].min()
        end_toa = group["ToA"].max()

        if (
            pd.notna(start_toa)
            and pd.notna(end_toa)
        ):
            observation_duration = (
                end_toa - start_toa
            )
        else:
            observation_duration = np.nan

        # -------------------------------------------------
        # Signal statistics
        # -------------------------------------------------

        frequency_mean = safe_mean(
            group["Frequency"]
        )

        frequency_std = safe_std(
            group["Frequency"]
        )

        frequency_median = safe_median(
            group["Frequency"]
        )

        frequency_mad = safe_mad(
            group["Frequency"]
        )

        pulse_width_mean = safe_mean(
            group["PulseWidth"]
        )

        pulse_width_std = safe_std(
            group["PulseWidth"]
        )

        aoa_mean = safe_mean(
            group["AoA"]
        )

        aoa_std = safe_std(
            group["AoA"]
        )

        amplitude_mean = safe_mean(
            group["Amplitude"]
        )

        amplitude_std = safe_std(
            group["Amplitude"]
        )

        # -------------------------------------------------
        # Emitter PRI statistics
        # -------------------------------------------------

        pri_values = pd.to_numeric(
            group["emitter_pri"],
            errors="coerce"
        ).dropna()

        pri_mean = safe_mean(pri_values)

        pri_std = safe_std(pri_values)

        pri_median = safe_median(pri_values)

        pri_mad = safe_mad(pri_values)

        pri_iqr = safe_iqr(pri_values)

        pri_p10 = safe_percentile(
            pri_values,
            10
        )

        pri_p25 = safe_percentile(
            pri_values,
            25
        )

        pri_p75 = safe_percentile(
            pri_values,
            75
        )

        pri_p90 = safe_percentile(
            pri_values,
            90
        )

        pri_min = (
            float(pri_values.min())
            if not pri_values.empty
            else np.nan
        )

        pri_max = (
            float(pri_values.max())
            if not pri_values.empty
            else np.nan
        )

        # -------------------------------------------------
        # Classical CV
        # -------------------------------------------------

        if (
            pd.notna(pri_mean)
            and pri_mean != 0
            and pd.notna(pri_std)
        ):
            pri_cv = (
                pri_std /
                abs(pri_mean)
            )
        else:
            pri_cv = np.nan

        # -------------------------------------------------
        # Robust CV
        # -------------------------------------------------

        pri_robust_cv = robust_cv(
            pri_median,
            pri_mad
        )

        # -------------------------------------------------
        # PRI outlier ratio
        # -------------------------------------------------

        pri_outlier_ratio = (
            calculate_outlier_ratio(
                pri_values
            )
        )

        # -------------------------------------------------
        # Frequency variation
        # -------------------------------------------------

        if (
            pd.notna(frequency_mean)
            and frequency_mean != 0
        ):
            frequency_cv = (
                frequency_std /
                abs(frequency_mean)
            )
        else:
            frequency_cv = np.nan

        # -------------------------------------------------
        # Pulse rate
        # -------------------------------------------------

        if (
            pd.notna(observation_duration)
            and observation_duration > 0
        ):
            pulse_rate = (
                pulse_count /
                observation_duration
            )
        else:
            pulse_rate = np.nan

        # -------------------------------------------------
        # Store all features
        # -------------------------------------------------

        records.append(
            {
                "emitter_id": emitter_id,
                "sequence_id": sequence_id,

                "pulse_count": pulse_count,

                "start_toa": start_toa,
                "end_toa": end_toa,
                "observation_duration":
                    observation_duration,

                # Signal features
                "frequency_mean":
                    frequency_mean,
                "frequency_std":
                    frequency_std,
                "frequency_median":
                    frequency_median,
                "frequency_mad":
                    frequency_mad,
                "frequency_cv":
                    frequency_cv,

                "pulse_width_mean":
                    pulse_width_mean,
                "pulse_width_std":
                    pulse_width_std,

                "aoa_mean":
                    aoa_mean,
                "aoa_std":
                    aoa_std,

                "amplitude_mean":
                    amplitude_mean,
                "amplitude_std":
                    amplitude_std,

                # PRI features
                "pri_mean":
                    pri_mean,
                "pri_std":
                    pri_std,
                "pri_median":
                    pri_median,
                "pri_mad":
                    pri_mad,
                "pri_iqr":
                    pri_iqr,

                "pri_p10":
                    pri_p10,
                "pri_p25":
                    pri_p25,
                "pri_p75":
                    pri_p75,
                "pri_p90":
                    pri_p90,

                "pri_min":
                    pri_min,
                "pri_max":
                    pri_max,

                "pri_cv":
                    pri_cv,
                "pri_robust_cv":
                    pri_robust_cv,

                "pri_outlier_ratio":
                    pri_outlier_ratio,

                # Activity
                "pulse_rate":
                    pulse_rate,
            }
        )

    return pd.DataFrame(records)