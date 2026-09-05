import sys
import numpy as np
from load_data import load_h5_data


def validate_data(file_path):

    result = load_h5_data(file_path)

    data = result["data"]
    labels = result["labels"]
    feature_names = result["feature_names"]

    print("\n" + "=" * 60)
    print("DATA VALIDATION")
    print("=" * 60)

    # --------------------------------------------------
    # 1. Basic shape validation
    # --------------------------------------------------

    print("\n1. SHAPE CHECK")

    print(f"Data shape   : {data.shape}")
    print(f"Labels shape : {labels.shape}")

    if len(data) == len(labels):
        print("PASS: Number of data rows matches number of labels.")
    else:
        print("FAIL: Data and labels have different lengths.")

    # --------------------------------------------------
    # 2. Feature validation
    # --------------------------------------------------

    print("\n2. FEATURE CHECK")

    print(f"Number of features: {data.shape[1]}")

    print("Feature names:")
    for i, name in enumerate(feature_names):
        print(f"  {i}: {name}")

    if data.shape[1] == len(feature_names):
        print("PASS: Feature count matches feature names.")
    else:
        print("FAIL: Feature count does not match feature names.")

    # --------------------------------------------------
    # 3. Missing value check
    # --------------------------------------------------

    print("\n3. MISSING VALUE CHECK")

    nan_count = np.isnan(data).sum()

    print(f"Total NaN values: {nan_count}")

    if nan_count == 0:
        print("PASS: No NaN values found.")
    else:
        print("WARNING: NaN values found.")

    # --------------------------------------------------
    # 4. Infinite value check
    # --------------------------------------------------

    print("\n4. INFINITE VALUE CHECK")

    inf_count = np.isinf(data).sum()

    print(f"Total infinite values: {inf_count}")

    if inf_count == 0:
        print("PASS: No infinite values found.")
    else:
        print("WARNING: Infinite values found.")

    # --------------------------------------------------
    # 5. Label validation
    # --------------------------------------------------

    print("\n5. LABEL CHECK")

    unique_labels, counts = np.unique(
        labels,
        return_counts=True
    )

    print(f"Number of unique labels: {len(unique_labels)}")

    print("\nLabel distribution:")

    for label, count in zip(unique_labels, counts):
        percentage = (count / len(labels)) * 100

        print(
            f"  Label {label:>3}: "
            f"{count:>6} observations "
            f"({percentage:.2f}%)"
        )

    # --------------------------------------------------
    # 6. Duplicate row check
    # --------------------------------------------------

    print("\n6. DUPLICATE CHECK")

    unique_rows = np.unique(data, axis=0)

    duplicate_count = len(data) - len(unique_rows)

    print(f"Total rows       : {len(data)}")
    print(f"Unique rows      : {len(unique_rows)}")
    print(f"Duplicate rows   : {duplicate_count}")

    if duplicate_count == 0:
        print("PASS: No duplicate rows found.")
    else:
        print("INFO: Duplicate rows detected.")

    # --------------------------------------------------
    # 7. Feature range check
    # --------------------------------------------------

    print("\n7. FEATURE RANGE CHECK")

    for i, name in enumerate(feature_names):

        minimum = np.min(data[:, i])
        maximum = np.max(data[:, i])
        mean = np.mean(data[:, i])

        print(f"\n{name}:")
        print(f"  Minimum : {minimum}")
        print(f"  Maximum : {maximum}")
        print(f"  Mean    : {mean}")

    # --------------------------------------------------
    # 8. Final validation summary
    # --------------------------------------------------

    print("\n" + "=" * 60)
    print("VALIDATION SUMMARY")
    print("=" * 60)

    checks_passed = 0
    total_checks = 4

    # Shape
    if len(data) == len(labels):
        checks_passed += 1

    # Feature count
    if data.shape[1] == len(feature_names):
        checks_passed += 1

    # NaN
    if nan_count == 0:
        checks_passed += 1

    # Infinite
    if inf_count == 0:
        checks_passed += 1

    print(f"Checks passed: {checks_passed}/{total_checks}")

    if checks_passed == total_checks:
        print("STATUS: DATA IS VALID")
    else:
        print("STATUS: DATA NEEDS ATTENTION")

    print("=" * 60)


if __name__ == "__main__":

    if len(sys.argv) != 2:

        print("\nUsage:")
        print(
            "python src/member1/validate_data.py "
            "data/config_1.h5"
        )

        sys.exit(1)

    validate_data(sys.argv[1])