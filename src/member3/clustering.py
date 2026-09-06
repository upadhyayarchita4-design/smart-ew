import numpy as np
import pandas as pd


SIGNAL_FEATURES = [
    "Frequency",
    "PulseWidth",
    "AoA",
    "Amplitude",
]


# ---------------------------------------------------------
# Configuration
# ---------------------------------------------------------

MAX_TRACK_GAP = 2_000_000.0

MIN_FEATURE_SCALE = {
    "Frequency": 1.0,
    "PulseWidth": 0.1,
    "AoA": 0.5,
    "Amplitude": 0.5,
}

FEATURE_WEIGHTS = {
    "Frequency": 0.40,
    "PulseWidth": 0.20,
    "AoA": 0.20,
    "Amplitude": 0.20,
}

FEATURE_THRESHOLD = 3.5

PRI_HISTORY_SIZE = 12

PRI_RATIO_LIMIT = 4.0

NEW_TRACK_COST = 3.5


# ---------------------------------------------------------
# Robust feature preparation
# ---------------------------------------------------------

def prepare_features(df):

    result = df.copy()

    for feature in SIGNAL_FEATURES:

        result[feature] = pd.to_numeric(
            result[feature],
            errors="coerce"
        )

        median = result[feature].median()

        result[feature] = (
            result[feature]
            .replace([np.inf, -np.inf], np.nan)
            .fillna(median)
        )

    return result


def calculate_global_scales(df):

    scales = {}

    for feature in SIGNAL_FEATURES:

        values = pd.to_numeric(
            df[feature],
            errors="coerce"
        ).dropna()

        if len(values) == 0:
            scales[feature] = MIN_FEATURE_SCALE[feature]
            continue

        q1 = values.quantile(0.25)
        q3 = values.quantile(0.75)

        iqr = float(q3 - q1)

        scales[feature] = max(
            iqr,
            MIN_FEATURE_SCALE[feature]
        )

    return scales


# ---------------------------------------------------------
# Feature distance
# ---------------------------------------------------------

def signal_distance(row, track, scales):

    distance = 0.0

    for feature in SIGNAL_FEATURES:

        value = float(row[feature])

        center = float(
            track["feature_medians"][feature]
        )

        scale = scales[feature]

        normalized = abs(value - center) / scale

        distance += (
            FEATURE_WEIGHTS[feature]
            * min(normalized, 10.0)
        )

    return float(distance)


# ---------------------------------------------------------
# PRI compatibility
# ---------------------------------------------------------

def estimate_expected_pri(track):

    history = track["pri_history"]

    if len(history) == 0:
        return None

    values = np.asarray(history, dtype=float)

    values = values[
        np.isfinite(values) &
        (values > 0)
    ]

    if len(values) == 0:
        return None

    return float(
        np.median(values)
    )


def pri_distance(current_gap, track):

    if current_gap is None:
        return 0.0

    if not np.isfinite(current_gap):
        return 0.0

    if current_gap <= 0:
        return 0.0

    expected = estimate_expected_pri(track)

    if expected is None:
        return 0.0

    ratio = max(
        current_gap,
        expected
    ) / min(
        current_gap,
        expected
    )

    # Very large observation gaps should not
    # automatically destroy the track.
    if ratio > PRI_RATIO_LIMIT:

        # Check whether the gap is approximately
        # a multiple of the expected PRI.
        multiple = current_gap / expected

        nearest_integer = max(
            1,
            round(multiple)
        )

        multiple_error = abs(
            multiple - nearest_integer
        ) / nearest_integer

        if multiple_error <= 0.20:

            return 0.5

        return 2.0

    return min(
        np.log1p(ratio),
        2.0
    )


# ---------------------------------------------------------
# Track creation
# ---------------------------------------------------------

def create_track(row, track_id):

    feature_medians = {}

    for feature in SIGNAL_FEATURES:
        feature_medians[feature] = float(
            row[feature]
        )

    return {
        "track_id": track_id,

        "feature_medians": feature_medians,

        "feature_values": {
            feature: [float(row[feature])]
            for feature in SIGNAL_FEATURES
        },

        "last_toa": float(row["ToA"]),

        "pri_history": [],

        "pulse_count": 1,

        "last_pulse_index": int(
            row["pulse_index"]
        ),

        "previous_toa": None,
    }


# ---------------------------------------------------------
# Track update
# ---------------------------------------------------------

def update_track(track, row):

    current_toa = float(row["ToA"])

    previous_toa = track["last_toa"]

    gap = current_toa - previous_toa

    if gap > 0:

        track["pri_history"].append(gap)

        if len(track["pri_history"]) > PRI_HISTORY_SIZE:

            track["pri_history"] = (
                track["pri_history"][-PRI_HISTORY_SIZE:]
            )

    track["last_toa"] = current_toa

    track["last_pulse_index"] = int(
        row["pulse_index"]
    )

    track["pulse_count"] += 1

    # Exponential-style robust update
    # prevents one abnormal pulse from
    # moving the track too much.

    alpha = 0.15

    for feature in SIGNAL_FEATURES:

        old_value = track[
            "feature_medians"
        ][feature]

        new_value = float(
            row[feature]
        )

        updated = (
            (1.0 - alpha) * old_value
            + alpha * new_value
        )

        track[
            "feature_medians"
        ][feature] = updated


# ---------------------------------------------------------
# Track association
# ---------------------------------------------------------

def calculate_assignment_cost(
    row,
    track,
    scales
):

    current_toa = float(row["ToA"])

    last_toa = float(
        track["last_toa"]
    )

    gap = current_toa - last_toa

    if gap <= 0:
        return np.inf

    if gap > MAX_TRACK_GAP:
        return np.inf

    signal_cost = signal_distance(
        row,
        track,
        scales
    )

    temporal_cost = pri_distance(
        gap,
        track
    )

    # Signal information is dominant.
    # Temporal information helps association.
    total_cost = (
        signal_cost
        + 0.75 * temporal_cost
    )

    return float(total_cost)


# ---------------------------------------------------------
# Main temporal association
# ---------------------------------------------------------

def temporal_track_association(df):

    result = prepare_features(df)

    scales = calculate_global_scales(result)

    tracks = {}

    assignments = []

    next_track_id = 0

    for _, row in result.iterrows():

        best_track = None
        best_cost = np.inf

        # -------------------------------------------------
        # Find compatible existing track
        # -------------------------------------------------

        for track_id, track in tracks.items():

            cost = calculate_assignment_cost(
                row,
                track,
                scales
            )

            if cost < best_cost:

                best_cost = cost

                best_track = track_id

        # -------------------------------------------------
        # Assign to existing track
        # -------------------------------------------------

        if (
            best_track is not None
            and best_cost <= FEATURE_THRESHOLD
        ):

            assignments.append(
                best_track
            )

            update_track(
                tracks[best_track],
                row
            )

        # -------------------------------------------------
        # Create a new emitter track
        # -------------------------------------------------

        else:

            track_id = next_track_id

            next_track_id += 1

            tracks[track_id] = create_track(
                row,
                track_id
            )

            assignments.append(
                track_id
            )

    result["cluster_id"] = assignments

    return result, tracks, scales


# ---------------------------------------------------------
# Temporal consistency refinement
# ---------------------------------------------------------

def temporal_refinement(df):

    result = df.copy()

    result = result.sort_values(
        "ToA",
        kind="mergesort"
    ).reset_index(drop=True)

    # Keep assignment chronology.
    # This function intentionally does not
    # use ground-truth labels.

    result["cluster_id"] = (
        result["cluster_id"]
        .astype(int)
    )

    return result


# ---------------------------------------------------------
# Cluster statistics
# ---------------------------------------------------------

def calculate_cluster_statistics(df):

    valid = df[
        df["cluster_id"] >= 0
    ].copy()

    if valid.empty:
        return pd.DataFrame()

    stats = (
        valid
        .groupby("cluster_id")
        .agg(
            pulse_count=("ToA", "size"),

            frequency_mean=(
                "Frequency",
                "mean"
            ),

            frequency_std=(
                "Frequency",
                "std"
            ),

            pulse_width_mean=(
                "PulseWidth",
                "mean"
            ),

            pulse_width_std=(
                "PulseWidth",
                "std"
            ),

            aoa_mean=(
                "AoA",
                "mean"
            ),

            aoa_std=(
                "AoA",
                "std"
            ),

            amplitude_mean=(
                "Amplitude",
                "mean"
            ),

            amplitude_std=(
                "Amplitude",
                "std"
            ),
        )
        .reset_index()
    )

    return stats