import h5py
import numpy as np
from pathlib import Path


FEATURE_NAMES = [
    "ToA",
    "Frequency",
    "PulseWidth",
    "AoA",
    "Amplitude",
]


def load_h5_data(file_path):
    """
    Load PDW data, labels and receiver metadata from an H5 file.

    Returns:
        dict containing:
            data
            labels
            feature_names
            receiver_metadata
    """

    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    with h5py.File(file_path, "r") as f:

        # Main PDW data
        data = np.asarray(f["data"][:])

        # Emitter labels
        labels = np.asarray(f["labels"][:]).reshape(-1)

        # Feature names
        feature_names = [
            name.decode("utf-8") if isinstance(name, bytes) else str(name)
            for name in f["metadata/feature_names"][:]
        ]

        # Receiver metadata
        receiver_metadata = {
            "dwell_centres_mhz": np.asarray(
                f["metadata/receiver/dwell_centres_mhz"][:]
            ),

            "dwell_times_s": np.asarray(
                f["metadata/receiver/dwell_times_s"][:]
            ),

            "freq_range_mhz": np.asarray(
                f["metadata/receiver/freq_range_mhz"][:]
            ),

            "start_position_km": np.asarray(
                f["metadata/receiver/start_position_km"][:]
            ),
        }

    # Basic consistency check
    if len(data) != len(labels):
        raise ValueError(
            f"Data/label mismatch: {len(data)} rows but "
            f"{len(labels)} labels"
        )

    return {
        "data": data,
        "labels": labels,
        "feature_names": feature_names,
        "receiver_metadata": receiver_metadata,
    }


if __name__ == "__main__":

    file_path = "data/config_1.h5"

    result = load_h5_data(file_path)

    print("\n" + "=" * 60)
    print("H5 DATA LOADED SUCCESSFULLY")
    print("=" * 60)

    print("Data shape:", result["data"].shape)
    print("Labels shape:", result["labels"].shape)

    print("\nFeatures:")
    for i, name in enumerate(result["feature_names"]):
        print(f"  {i}: {name}")

    print("\nReceiver metadata:")
    for key, value in result["receiver_metadata"].items():
        print(f"  {key}: {value}")

    print("\nFirst 5 observations:")
    print(result["data"][:5])

    print("\nFirst 5 labels:")
    print(result["labels"][:5])

    print("=" * 60)