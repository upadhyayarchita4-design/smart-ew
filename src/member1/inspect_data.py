import sys
from load_data import load_h5_data


def inspect_data(file_path):

    result = load_h5_data(file_path)

    data = result["data"]
    labels = result["labels"]
    feature_names = result["feature_names"]

    print("\n" + "=" * 60)
    print("DATA INSPECTION")
    print("=" * 60)

    print(f"\nNumber of observations: {len(data)}")
    print(f"Number of features: {data.shape[1]}")

    print("\nFeature names:")
    for i, name in enumerate(feature_names):
        print(f"  {i}: {name}")

    print("\nData shape:")
    print(data.shape)

    print("\nLabel shape:")
    print(labels.shape)

    print("\nUnique labels:")
    unique_labels = sorted(set(labels.tolist()))
    print(unique_labels)

    print(f"\nNumber of unique labels: {len(unique_labels)}")

    print("\nFirst 5 observations:")
    print(data[:5])

    print("\nFirst 5 labels:")
    print(labels[:5])

    print("=" * 60)


if __name__ == "__main__":

    if len(sys.argv) != 2:
        print("Usage:")
        print("python src/member1/inspect_data.py data/config_1.h5")
        sys.exit(1)

    inspect_data(sys.argv[1])