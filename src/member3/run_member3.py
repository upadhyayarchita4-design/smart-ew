import os
import sys


# ---------------------------------------------------------
# Make project root available
# ---------------------------------------------------------

PROJECT_ROOT = os.path.abspath(
    os.path.join(
        os.path.dirname(__file__),
        "..",
        ".."
    )
)

if PROJECT_ROOT not in sys.path:
    sys.path.insert(
        0,
        PROJECT_ROOT
    )


# ---------------------------------------------------------
# Member 3 imports
# ---------------------------------------------------------

from src.member3.deinterleave import (
    deinterleave
)

from src.member3.sequence_builder import (
    build_emitter_sequences
)


# ---------------------------------------------------------
# Paths
# ---------------------------------------------------------

INPUT_FILE = os.path.join(
    PROJECT_ROOT,
    "outputs",
    "member1",
    "processed",
    "cleaned_data.csv"
)

OUTPUT_DIR = os.path.join(
    PROJECT_ROOT,
    "outputs",
    "member3",
    "processed"
)

DEINTERLEAVED_FILE = os.path.join(
    OUTPUT_DIR,
    "deinterleaved_data.csv"
)

SEQUENCE_FILE = os.path.join(
    OUTPUT_DIR,
    "emitter_sequences.csv"
)


# ---------------------------------------------------------
# Main
# ---------------------------------------------------------

def main():

    print("\n")
    print("#" * 70)
    print("# SMART EW SCAN STRATEGY")
    print("# MEMBER 3 PIPELINE")
    print("#" * 70)

    # -----------------------------------------------------
    # Check input
    # -----------------------------------------------------

    if not os.path.exists(INPUT_FILE):

        raise FileNotFoundError(
            "\nMember 1 output not found:\n"
            f"{INPUT_FILE}\n\n"
            "Run Member 1 first."
        )

    os.makedirs(
        OUTPUT_DIR,
        exist_ok=True
    )

    # -----------------------------------------------------
    # Step 1 - Deinterleave
    # -----------------------------------------------------

    deinterleaved = deinterleave(
        INPUT_FILE,
        DEINTERLEAVED_FILE
    )

    # -----------------------------------------------------
    # Step 2 - Build sequences
    # -----------------------------------------------------

    sequences = build_emitter_sequences(
        deinterleaved,
        SEQUENCE_FILE
    )

    # -----------------------------------------------------
    # Final
    # -----------------------------------------------------

    print("\n")
    print("#" * 70)
    print("# MEMBER 3 FINISHED")
    print("#" * 70)

    print(
        f"\nDeinterleaved data:\n"
        f"{DEINTERLEAVED_FILE}"
    )

    print(
        f"\nEmitter sequences:\n"
        f"{SEQUENCE_FILE}"
    )

    print(
        "\nThese outputs are ready for Member 4."
    )


if __name__ == "__main__":
    main()