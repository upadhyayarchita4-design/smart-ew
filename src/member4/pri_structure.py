import numpy as np
import pandas as pd


# =========================================================
# PRI STRUCTURE ANALYSIS
# =========================================================
#
# Purpose:
# Detect whether an emitter's PRI behavior is:
#
#   periodic
#   jittered
#   staggered
#   agile
#   unknown
#
# This code is completely data-driven.
#
# It does NOT assume:
#   - config_1
#   - number of emitters
#   - emitter IDs
#   - number of rows
#   - number of labels
#
# =========================================================


# ---------------------------------------------------------
# Clean PRI values
# ---------------------------------------------------------

def clean_pri(values):
    """
    Convert PRI values to numeric values and remove
    invalid/non-positive values.
    """

    pri = pd.to_numeric(
        pd.Series(values),
        errors="coerce"
    )

    pri = pri.replace(
        [np.inf, -np.inf],
        np.nan
    )

    pri = pri.dropna()

    pri = pri[pri > 0]

    return pri.to_numpy(dtype=float)


# ---------------------------------------------------------
# Robust median
# ---------------------------------------------------------

def robust_median(values):
    """
    Calculate median of valid PRI values.
    """

    pri = clean_pri(values)

    if len(pri) == 0:
        return np.nan

    return float(
        np.median(pri)
    )


# ---------------------------------------------------------
# Robust MAD
# ---------------------------------------------------------

def robust_mad(values):
    """
    Calculate Median Absolute Deviation.
    """

    pri = clean_pri(values)

    if len(pri) == 0:
        return np.nan

    median = np.median(pri)

    mad = np.median(
        np.abs(pri - median)
    )

    return float(mad)


# ---------------------------------------------------------
# Detect PRI structure
# ---------------------------------------------------------

def detect_pri_structure(values):
    """
    Detect temporal PRI structure for one emitter.

    The PRI distribution is analysed in log10 space.

    This is useful because PRI values may span several
    orders of magnitude.

    Returns a dictionary containing:

        dominant_pri
        dominant_concentration
        mode_count
        pri_robust_cv
        pri_structure
    """

    # -----------------------------------------------------
    # Clean data
    # -----------------------------------------------------

    pri = clean_pri(values)

    result = {
        "dominant_pri": np.nan,
        "dominant_concentration": np.nan,
        "mode_count": 0,
        "pri_robust_cv": np.nan,
        "pri_structure": "unknown",
    }

    # -----------------------------------------------------
    # Not enough observations
    # -----------------------------------------------------

    if len(pri) < 5:
        return result

    # -----------------------------------------------------
    # Median
    # -----------------------------------------------------

    median = float(
        np.median(pri)
    )

    # -----------------------------------------------------
    # MAD
    # -----------------------------------------------------

    mad = float(
        np.median(
            np.abs(
                pri - median
            )
        )
    )

    # -----------------------------------------------------
    # Robust coefficient of variation
    # -----------------------------------------------------

    if median > 0:

        robust_cv = (
            1.4826 * mad / median
        )

    else:

        robust_cv = np.nan

    result["pri_robust_cv"] = float(
        robust_cv
    )

    # -----------------------------------------------------
    # Convert PRI to log scale
    # -----------------------------------------------------

    log_pri = np.log10(pri)

    data_min = float(
        np.min(log_pri)
    )

    data_max = float(
        np.max(log_pri)
    )

    # -----------------------------------------------------
    # Completely identical PRI
    # -----------------------------------------------------

    if np.isclose(
        data_min,
        data_max
    ):

        result["dominant_pri"] = float(
            10 ** data_min
        )

        result["dominant_concentration"] = 1.0

        result["mode_count"] = 1

        result["pri_structure"] = "periodic"

        return result

    # -----------------------------------------------------
    # Calculate IQR in log domain
    # -----------------------------------------------------

    q25, q75 = np.percentile(
        log_pri,
        [25, 75]
    )

    iqr = float(
        q75 - q25
    )

    # -----------------------------------------------------
    # Data-driven histogram bin width
    # -----------------------------------------------------

    if iqr > 0:

        bin_width = (
            2.0
            * iqr
            / (
                len(log_pri)
                ** (1.0 / 3.0)
            )
        )

    else:

        bin_width = 0.1

    # Avoid extremely tiny bins.
    bin_width = max(
        float(bin_width),
        0.02
    )

    # -----------------------------------------------------
    # Create histogram edges
    # -----------------------------------------------------

    bins = np.arange(
        data_min,
        data_max + bin_width,
        bin_width
    )

    # -----------------------------------------------------
    # Safety:
    # ensure at least two bin edges
    # -----------------------------------------------------

    if len(bins) < 2:

        bins = np.array(
            [
                data_min,
                data_max
            ],
            dtype=float
        )

    # -----------------------------------------------------
    # Safety:
    # if edges are still identical
    # -----------------------------------------------------

    if np.isclose(
        bins[0],
        bins[-1]
    ):

        bins = np.array(
            [
                data_min,
                data_min + max(
                    bin_width,
                    1e-6
                )
            ],
            dtype=float
        )

    # -----------------------------------------------------
    # Histogram
    # -----------------------------------------------------

    counts, edges = np.histogram(
        log_pri,
        bins=bins
    )

    # -----------------------------------------------------
    # Empty histogram protection
    # -----------------------------------------------------

    if len(counts) == 0:

        return result

    if counts.sum() == 0:

        return result

    # -----------------------------------------------------
    # Smooth histogram
    # -----------------------------------------------------

    smooth_counts = np.convolve(
        counts.astype(float),
        np.array(
            [1.0, 2.0, 1.0]
        ),
        mode="same"
    )

    # -----------------------------------------------------
    # Detect peaks
    # -----------------------------------------------------

    peaks = []

    number_of_bins = len(
        smooth_counts
    )

    # -----------------------------------------------------
    # Only one histogram bin
    # -----------------------------------------------------

    if number_of_bins == 1:

        peaks = [0]

    # -----------------------------------------------------
    # Two bins
    # -----------------------------------------------------

    elif number_of_bins == 2:

        peaks = [
            int(
                np.argmax(
                    smooth_counts
                )
            )
        ]

    # -----------------------------------------------------
    # Three or more bins
    # -----------------------------------------------------

    else:

        # Interior peaks
        for i in range(
            1,
            number_of_bins - 1
        ):

            left = smooth_counts[
                i - 1
            ]

            current = smooth_counts[
                i
            ]

            right = smooth_counts[
                i + 1
            ]

            if (
                current >= left
                and
                current >= right
                and
                current > 0
            ):

                peaks.append(i)

        # -------------------------------------------------
        # Check first bin
        # -------------------------------------------------

        if (
            smooth_counts[0]
            >= smooth_counts[1]
            and
            smooth_counts[0] > 0
        ):

            peaks.append(0)

        # -------------------------------------------------
        # Check last bin
        # -------------------------------------------------

        last = number_of_bins - 1

        if (
            smooth_counts[last]
            >= smooth_counts[last - 1]
            and
            smooth_counts[last] > 0
        ):

            peaks.append(last)

    # -----------------------------------------------------
    # Remove duplicate peaks
    # -----------------------------------------------------

    peaks = sorted(
        set(peaks)
    )

    # -----------------------------------------------------
    # Fallback to strongest bin
    # -----------------------------------------------------

    if not peaks:

        peaks = [
            int(
                np.argmax(
                    smooth_counts
                )
            )
        ]

    # -----------------------------------------------------
    # Strongest peak
    # -----------------------------------------------------

    strongest = float(
        np.max(
            smooth_counts[
                peaks
            ]
        )
    )

    # -----------------------------------------------------
    # Keep meaningful peaks
    #
    # A peak must have at least 15% of the strength
    # of the strongest peak.
    # -----------------------------------------------------

    meaningful_peaks = []

    for peak in peaks:

        if (
            smooth_counts[peak]
            >= 0.15 * strongest
        ):

            meaningful_peaks.append(
                peak
            )

    # -----------------------------------------------------
    # Fallback if no meaningful peak
    # -----------------------------------------------------

    if not meaningful_peaks:

        strongest_peak = int(
            np.argmax(
                smooth_counts
            )
        )

        meaningful_peaks = [
            strongest_peak
        ]

    # -----------------------------------------------------
    # Number of modes
    # -----------------------------------------------------

    mode_count = len(
        meaningful_peaks
    )

    result["mode_count"] = int(
        mode_count
    )

    # -----------------------------------------------------
    # Find dominant mode
    # -----------------------------------------------------

    dominant_bin = max(
        meaningful_peaks,
        key=lambda x:
            smooth_counts[x]
    )

    # -----------------------------------------------------
    # Calculate dominant PRI safely
    # -----------------------------------------------------

    if (
        dominant_bin + 1
        < len(edges)
    ):

        lower_edge = edges[
            dominant_bin
        ]

        upper_edge = edges[
            dominant_bin + 1
        ]

        dominant_log_pri = (
            lower_edge
            + upper_edge
        ) / 2.0

    else:

        # This handles the final histogram bin.
        dominant_log_pri = edges[
            dominant_bin
        ]

    dominant_pri = (
        10 ** dominant_log_pri
    )

    result["dominant_pri"] = float(
        dominant_pri
    )

    # -----------------------------------------------------
    # Dominant mode concentration
    # -----------------------------------------------------

    total_strength = float(
        np.sum(
            smooth_counts
        )
    )

    if total_strength > 0:

        concentration = (
            smooth_counts[
                dominant_bin
            ]
            /
            total_strength
        )

    else:

        concentration = np.nan

    result[
        "dominant_concentration"
    ] = float(
        concentration
    )

    # -----------------------------------------------------
    # Classify PRI structure
    # -----------------------------------------------------

    # One dominant mode
    if mode_count == 1:

        # Very small variation
        if (
            np.isfinite(
                robust_cv
            )
            and
            robust_cv < 0.05
        ):

            structure = "periodic"

        # Moderate variation
        elif (
            np.isfinite(
                robust_cv
            )
            and
            robust_cv < 0.20
        ):

            structure = "jittered"

        # No strong stability
        else:

            structure = "agile"

    # Multiple meaningful modes
    elif mode_count > 1:

        # Several recurring modes
        if (
            np.isfinite(
                concentration
            )
            and
            concentration < 0.70
        ):

            structure = "staggered"

        else:

            structure = "jittered"

    else:

        structure = "unknown"

    result[
        "pri_structure"
    ] = structure

    return result


# =========================================================
# Calculate PRI structure for every discovered emitter
# =========================================================

def calculate_pri_structure_features(df):
    """
    Calculate PRI structure features for every emitter
    found in the input dataframe.

    Emitter IDs are discovered dynamically.
    """

    # -----------------------------------------------------
    # Validate input
    # -----------------------------------------------------

    required_columns = [
        "emitter_id",
        "emitter_pri",
    ]

    missing = [
        column
        for column in required_columns
        if column not in df.columns
    ]

    if missing:

        raise ValueError(
            "Missing required columns: "
            f"{missing}"
        )

    records = []

    # -----------------------------------------------------
    # Automatically discover emitters
    # -----------------------------------------------------

    for emitter_id, group in df.groupby(
        "emitter_id"
    ):

        features = detect_pri_structure(
            group["emitter_pri"]
        )

        features[
            "emitter_id"
        ] = emitter_id

        records.append(
            features
        )

    # -----------------------------------------------------
    # No emitters
    # -----------------------------------------------------

    if not records:

        return pd.DataFrame(
            columns=[
                "emitter_id",
                "dominant_pri",
                "dominant_concentration",
                "mode_count",
                "pri_robust_cv",
                "pri_structure",
            ]
        )

    # -----------------------------------------------------
    # Convert to DataFrame
    # -----------------------------------------------------

    result = pd.DataFrame(
        records
    )

    # -----------------------------------------------------
    # Sort dynamically by emitter ID
    # -----------------------------------------------------

    result = result.sort_values(
        "emitter_id"
    )

    result = result.reset_index(
        drop=True
    )

    return result