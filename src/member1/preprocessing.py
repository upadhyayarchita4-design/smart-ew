import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler

from load_data import load_h5_data


def preprocess_data(file_path, output_dir="outputs/member1/processed"):
    """
    Preprocess H5 PDW data.

    Creates:
        1. cleaned_data.csv
           Original physical values + labels

        2. scaled_data.csv
           Standardized feature values + labels

        3. scaler_parameters.csv
           Mean and standard deviation used for scaling
    """

    # --------------------------------------------------
    # 1. Load data
    # --------------------------------------------------

    result = load_h5_data(file_path)

    data = result["data"]
    labels = result["labels"]
    feature_names = result["feature_names"]

    print("\n" + "=" * 60)
    print("PREPROCESSING DATA")
    print("=" * 60)

    print(f"\nInput data shape: {data.shape}")
    print(f"Number of labels: {len(labels)}")

    # --------------------------------------------------
    # 2. Create DataFrame
    # --------------------------------------------------

    df = pd.DataFrame(
        data,
        columns=feature_names
    )

    # Keep labels unchanged
    df["Label"] = labels

    print("\nDataFrame created successfully.")

    # --------------------------------------------------
    # 3. Check missing values
    # --------------------------------------------------

    missing_values = df.isnull().sum().sum()

    print(f"Missing values: {missing_values}")

    if missing_values > 0:
        print("Removing rows containing missing values...")

        df = df.dropna().reset_index(drop=True)

    # --------------------------------------------------
    # 4. Remove infinite values
    # --------------------------------------------------

    numeric_features = feature_names

    infinite_mask = np.isinf(
        df[numeric_features].to_numpy()
    ).any(axis=1)

    infinite_count = infinite_mask.sum()

    print(f"Infinite-value rows: {infinite_count}")

    if infinite_count > 0:
        print("Removing rows containing infinite values...")

        df = df.loc[
            ~infinite_mask
        ].reset_index(drop=True)

    # --------------------------------------------------
    # 5. Preserve original cleaned data
    # --------------------------------------------------

    cleaned_df = df.copy()

    # --------------------------------------------------
    # 6. Scale features for ML
    # --------------------------------------------------

    scaler = StandardScaler()

    scaled_values = scaler.fit_transform(
        cleaned_df[feature_names]
    )

    scaled_df = pd.DataFrame(
        scaled_values,
        columns=feature_names
    )

    # Labels remain unchanged
    scaled_df["Label"] = cleaned_df["Label"].values

    # --------------------------------------------------
    # 7. Create output directory
    # --------------------------------------------------

    output_path = Path(output_dir)
    output_path.mkdir(
        parents=True,
        exist_ok=True
    )

    # --------------------------------------------------
    # 8. Save cleaned data
    # --------------------------------------------------

    cleaned_file = output_path / "cleaned_data.csv"

    cleaned_df.to_csv(
        cleaned_file,
        index=False
    )

    # --------------------------------------------------
    # 9. Save scaled data
    # --------------------------------------------------

    scaled_file = output_path / "scaled_data.csv"

    scaled_df.to_csv(
        scaled_file,
        index=False
    )

    # --------------------------------------------------
    # 10. Save scaler parameters
    # --------------------------------------------------

    scaler_file = output_path / "scaler_parameters.csv"

    scaler_parameters = pd.DataFrame({
        "Feature": feature_names,
        "Mean": scaler.mean_,
        "Standard_Deviation": scaler.scale_
    })

    scaler_parameters.to_csv(
        scaler_file,
        index=False
    )

    # --------------------------------------------------
    # 11. Display summary
    # --------------------------------------------------

    print("\n" + "=" * 60)
    print("PREPROCESSING COMPLETE")
    print("=" * 60)

    print(f"\nFinal number of observations: {len(cleaned_df)}")

    print("\nOutput files:")

    print(f"  {cleaned_file}")
    print(f"  {scaled_file}")
    print(f"  {scaler_file}")

    print("\nOriginal feature values are preserved in:")
    print("  cleaned_data.csv")

    print("\nScaled feature values are stored in:")
    print("  scaled_data.csv")

    print("\nLabels were NOT scaled or changed.")

    print("=" * 60)

    return {
        "cleaned_data": cleaned_df,
        "scaled_data": scaled_df,
        "scaler": scaler
    }


if __name__ == "__main__":

    if len(sys.argv) != 2:

        print("\nUsage:")
        print(
            "python src/member1/preprocessing.py "
            "data/config_1.h5"
        )

        sys.exit(1)

    preprocess_data(sys.argv[1])