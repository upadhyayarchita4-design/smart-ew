import sys
from pathlib import Path

from load_data import load_h5_data
from validate_data import validate_data
from preprocessing import preprocess_data


def run_pipeline(file_path):
    """
    Complete Member 1 data pipeline.

    Steps:
        1. Load H5 data
        2. Validate data
        3. Preprocess data
        4. Save processed outputs
    """

    file_path = Path(file_path)

    print("\n" + "=" * 70)
    print("SMART EW - MEMBER 1 DATA PIPELINE")
    print("=" * 70)

    # --------------------------------------------------
    # STEP 1: LOAD
    # --------------------------------------------------

    print("\n[STEP 1/3] LOADING DATA")
    print("-" * 70)

    result = load_h5_data(file_path)

    print(f"Data shape   : {result['data'].shape}")
    print(f"Labels shape : {result['labels'].shape}")
    print(f"Features     : {result['feature_names']}")

    print("PASS: Data loaded successfully.")

    # --------------------------------------------------
    # STEP 2: VALIDATE
    # --------------------------------------------------

    print("\n[STEP 2/3] VALIDATING DATA")
    print("-" * 70)

    validate_data(file_path)

    print("\nPASS: Validation completed.")

    # --------------------------------------------------
    # STEP 3: PREPROCESS
    # --------------------------------------------------

    print("\n[STEP 3/3] PREPROCESSING DATA")
    print("-" * 70)

    processed = preprocess_data(file_path)

    cleaned_data = processed["cleaned_data"]
    scaled_data = processed["scaled_data"]

    print("\nPASS: Preprocessing completed.")

    # --------------------------------------------------
    # FINAL SUMMARY
    # --------------------------------------------------

    print("\n" + "=" * 70)
    print("PIPELINE COMPLETED SUCCESSFULLY")
    print("=" * 70)

    print(f"\nInput file:")
    print(f"  {file_path}")

    print(f"\nFinal observations:")
    print(f"  {len(cleaned_data)}")

    print(f"\nFeatures:")
    for feature in result["feature_names"]:
        print(f"  - {feature}")

    print(f"\nUnique emitters:")
    print(f"  {cleaned_data['Label'].nunique()}")

    print("\nGenerated files:")
    print("  outputs/member1/processed/cleaned_data.csv")
    print("  outputs/member1/processed/scaled_data.csv")
    print("  outputs/member1/processed/scaler_parameters.csv")

    print("\nMember 1 data pipeline is ready.")
    print("=" * 70)


if __name__ == "__main__":

    if len(sys.argv) != 2:

        print("\nUsage:")
        print(
            "python src/member1/data_pipeline.py "
            "data/config_1.h5"
        )

        sys.exit(1)

    run_pipeline(sys.argv[1])