import argparse
import pandas as pd

from src.signal_analysis import (
    save_member2_output
)


def main():

    parser = argparse.ArgumentParser(
        description="Member 2 Signal & Feature Analysis"
    )

    parser.add_argument(
        "input_csv",
        help="Input PDW CSV from Member 1"
    )

    parser.add_argument(
        "output_csv",
        help="Output feature CSV for Member 3"
    )

    args = parser.parse_args()

    print("================================")
    print(" Smart EW - Member 2")
    print(" Signal & Feature Analysis")
    print("================================")

    print(
        f"Reading: {args.input_csv}"
    )

    pdws = pd.read_csv(
        args.input_csv
    )

    print(
        f"PDWs loaded: {len(pdws)}"
    )

    result = save_member2_output(
        pdws,
        args.output_csv
    )

    print(
        f"Feature rows created: {len(result)}"
    )

    print(
        f"Saved to: {args.output_csv}"
    )

    print("Member 2 completed.")


if __name__ == "__main__":
    main()