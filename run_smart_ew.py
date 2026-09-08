from pathlib import Path
import subprocess
import sys


PROJECT_ROOT = Path(__file__).resolve().parent
PYTHON = sys.executable


def run_step(title, command):
    print("\n" + "=" * 70)
    print(title)
    print("=" * 70)

    result = subprocess.run(
        command,
        cwd=PROJECT_ROOT,
        check=False
    )

    if result.returncode != 0:
        raise RuntimeError(
            f"{title} failed with exit code "
            f"{result.returncode}"
        )

    print(f"\nPASS: {title}")


def main():

    if len(sys.argv) != 2:
        print(
            "\nUsage:\n"
            "  python run_smart_ew.py data/config_1.h5\n"
            "  python run_smart_ew.py data/config_2.h5\n"
        )
        sys.exit(1)

    config_file = Path(sys.argv[1])

    if not config_file.exists():
        raise FileNotFoundError(
            f"Configuration file not found:\n{config_file}"
        )

    print("\n" + "#" * 70)
    print("# SMART EW SCAN STRATEGY - MASTER PIPELINE")
    print("#" * 70)

    print(f"\nSelected configuration:")
    print(f"  {config_file}")

    # ---------------------------------------------------------
    # MEMBER 1
    # ---------------------------------------------------------

    run_step(
        "MEMBER 1 - DATA PIPELINE",
        [
            PYTHON,
            "src/member1/data_pipeline.py",
            str(config_file)
        ]
    )

    # ---------------------------------------------------------
    # MEMBER 2
    # ---------------------------------------------------------

    run_step(
        "MEMBER 2 - SIGNAL & FEATURE ANALYSIS",
        [
            PYTHON,
            "member2/run_member2.py",
            "outputs/member1/processed/cleaned_data.csv",
            "outputs/member2/processed/output_member2.csv"
        ]
    )

    # ---------------------------------------------------------
    # MEMBER 3
    # ---------------------------------------------------------

    run_step(
        "MEMBER 3 - TEMPORAL DEINTERLEAVING",
        [
            PYTHON,
            "src/member3/run_member3.py"
        ]
    )

    # ---------------------------------------------------------
    # MEMBER 4 - EMITTER STATE
    # ---------------------------------------------------------

    run_step(
        "MEMBER 4 - EMITTER STATE ESTIMATION",
        [
            PYTHON,
            "src/member4/run_member4.py"
        ]
    )

    # ---------------------------------------------------------
    # MEMBER 4 - LSTM STATE UPDATE
    # ---------------------------------------------------------

    run_step(
        "MEMBER 4 - LSTM PREDICTION / STATE UPDATE",
        [
            PYTHON,
            "src/member4/update_emitter_state.py"
        ]
    )

    # ---------------------------------------------------------
    # MEMBER 5
    # ---------------------------------------------------------

    run_step(
        "MEMBER 5 - THREAT & SCAN STRATEGY",
        [
            PYTHON,
            "src/member5/run_member5.py"
        ]
    )

    # ---------------------------------------------------------
    # COMPLETE
    # ---------------------------------------------------------

    print("\n" + "#" * 70)
    print("# SMART EW PIPELINE COMPLETED SUCCESSFULLY")
    print("#" * 70)

    print("\nConfiguration processed:")
    print(f"  {config_file}")

    print("\nFinal outputs:")
    print("  Member 1 : outputs/member1/processed/")
    print("  Member 2 : outputs/member2/processed/")
    print("  Member 3 : outputs/member3/processed/")
    print("  Member 4 : outputs/member4/processed/")
    print("  Member 5 : outputs/member5/processed/")

    print("\nDashboard can now read the updated results.")


if __name__ == "__main__":
    main()