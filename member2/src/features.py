import numpy as np
import pandas as pd


FEATURE_ALIASES = {
    "toa": [
        "ToA", "TOA", "toa",
        "TimeOfArrival", "time_of_arrival"
    ],
    "frequency_mhz": [
        "Frequency", "frequency",
        "freq", "Frequency_MHz", "frequency_mhz"
    ],
    "pulse_width_us": [
        "PulseWidth", "pulse_width",
        "PW", "pw", "Pulse_Width"
    ],
    "aoa_deg": [
        "AoA", "AOA", "aoa",
        "AngleOfArrival", "angle_of_arrival"
    ],
    "amplitude": [
        "Amplitude", "amplitude",
        "amp", "power", "Power"
    ],
    "label": [
        "label", "Label",
        "emitter_id", "EmitterID",
        "transmitter_id", "TransmitterID",
        "class", "Class"
    ]
}


def find_column(df, aliases):
    for column in aliases:
        if column in df.columns:
            return column
    return None


def standardize_columns(df, require_label=False):
    """
    Convert Member 1 PDW columns into the common Member 2 format.
    """

    df = df.copy()

    rename_map = {}

    for canonical_name, aliases in FEATURE_ALIASES.items():
        found = find_column(df, aliases)

        if found is not None:
            rename_map[found] = canonical_name

    df = df.rename(columns=rename_map)

    required = [
        "toa",
        "frequency_mhz",
        "pulse_width_us",
        "aoa_deg",
        "amplitude"
    ]

    if require_label:
        required.append("label")

    missing = [
        column for column in required
        if column not in df.columns
    ]

    if missing:
        raise ValueError(
            f"Missing required columns: {missing}"
        )

    for column in required:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    df = df.dropna(subset=required)

    return df


def calculate_pri(toa):
    """
    PRI = difference between consecutive pulse arrival times.
    """

    toa = np.asarray(toa, dtype=float)

    toa = np.sort(toa)

    if len(toa) < 2:
        return np.array([])

    return np.diff(toa)


def robust_snr_db(amplitude):
    """
    Robust SNR-like measure based on median and MAD.

    This is a relative signal-strength indicator.
    It is not a calibrated receiver SNR.
    """

    amplitude = np.asarray(amplitude, dtype=float)

    if len(amplitude) == 0:
        return np.nan

    median = np.median(amplitude)

    mad = np.median(
        np.abs(amplitude - median)
    )

    if mad == 0:
        mad = 1e-9

    return float(
        20 * np.log10(
            max(
                np.abs(median) / mad,
                1e-9
            )
        )
    )


def extract_emitter_features(df):
    """
    Extract statistical features for each actual label.

    No fixed number of emitters is assumed.
    """

    df = standardize_columns(
        df,
        require_label=True
    )

    results = []

    for emitter_id, group in df.groupby("label"):

        frequencies = group["frequency_mhz"].values
        toa = group["toa"].values
        pw = group["pulse_width_us"].values
        aoa = group["aoa_deg"].values
        amplitude = group["amplitude"].values

        pri = calculate_pri(toa)

        row = {
            "emitter_id": emitter_id,

            "pulse_count": len(group),

            "frequency_mean_mhz":
                np.mean(frequencies),

            "frequency_std_mhz":
                np.std(frequencies),

            "frequency_min_mhz":
                np.min(frequencies),

            "frequency_max_mhz":
                np.max(frequencies),

            "bandwidth_mhz":
                np.max(frequencies)
                - np.min(frequencies),

            "pri_mean":
                np.mean(pri) if len(pri) else np.nan,

            "pri_std":
                np.std(pri) if len(pri) else np.nan,

            "pri_min":
                np.min(pri) if len(pri) else np.nan,

            "pri_max":
                np.max(pri) if len(pri) else np.nan,

            "pw_mean_us":
                np.mean(pw),

            "pw_std":
                np.std(pw),

            "aoa_mean_deg":
                np.mean(aoa),

            "aoa_std_deg":
                np.std(aoa),

            "amplitude_mean":
                np.mean(amplitude),

            "amplitude_std":
                np.std(amplitude),

            "snr_proxy_db":
                robust_snr_db(amplitude),

            "toa_start":
                np.min(toa),

            "toa_end":
                np.max(toa),

            "observation_duration":
                np.max(toa) - np.min(toa)
        }

        results.append(row)

    return pd.DataFrame(results)


def extract_candidate_features(df, bin_mhz=5.0):
    """
    Used when labels are unavailable.

    Frequency bins create temporary candidates.
    These are NOT final emitter identities.
    """

    df = standardize_columns(df)

    temp = df.copy()

    temp["candidate_bin"] = (
        np.floor(
            temp["frequency_mhz"] / bin_mhz
        ) * bin_mhz
    )

    results = []

    for candidate, group in temp.groupby(
        "candidate_bin"
    ):

        toa = group["toa"].values
        pri = calculate_pri(toa)

        results.append({
            "candidate_id": candidate,

            "pulse_count": len(group),

            "frequency_mean_mhz":
                group["frequency_mhz"].mean(),

            "frequency_std_mhz":
                group["frequency_mhz"].std(),

            "frequency_min_mhz":
                group["frequency_mhz"].min(),

            "frequency_max_mhz":
                group["frequency_mhz"].max(),

            "bandwidth_mhz":
                group["frequency_mhz"].max()
                - group["frequency_mhz"].min(),

            "pri_mean":
                np.mean(pri)
                if len(pri)
                else np.nan,

            "pri_std":
                np.std(pri)
                if len(pri)
                else np.nan,

            "pw_mean_us":
                group["pulse_width_us"].mean(),

            "pw_std":
                group["pulse_width_us"].std(),

            "aoa_mean_deg":
                group["aoa_deg"].mean(),

            "aoa_std_deg":
                group["aoa_deg"].std(),

            "amplitude_mean":
                group["amplitude"].mean(),

            "amplitude_std":
                group["amplitude"].std(),

            "snr_proxy_db":
                robust_snr_db(
                    group["amplitude"]
                ),

            "toa_start":
                group["toa"].min(),

            "toa_end":
                group["toa"].max(),

            "observation_duration":
                group["toa"].max()
                - group["toa"].min()
        })

    return pd.DataFrame(results)