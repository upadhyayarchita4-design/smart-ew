from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[2]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(
        0,
        str(PROJECT_ROOT),
    )


from src.member5.threat_assessment import (
    load_emitter_state,
    calculate_threat,
    save_threat_assessment,
)

from src.member5.scan_environment import (
    load_threat_data,
    create_environment,
    save_environment,
)

from src.member5.scan_strategy import (
    load_environment,
    generate_strategy,
    save_strategy,
)


def main():

    print("=" * 70)
    print("MEMBER 5 COMPLETE PIPELINE")
    print("=" * 70)

    # ========================================================
    # STEP 1
    # ========================================================

    print("\n[1/3] Threat assessment")

    emitter_state = load_emitter_state()

    threat_data = calculate_threat(
        emitter_state
    )

    save_threat_assessment(
        threat_data
    )

    # ========================================================
    # STEP 2
    # ========================================================

    print("\n[2/3] Scan environment")

    threat_data = load_threat_data()

    environment = create_environment(
        threat_data
    )

    save_environment(
        environment
    )

    # ========================================================
    # STEP 3
    # ========================================================

    print("\n[3/3] Scan strategy")

    environment = load_environment()

    strategy = generate_strategy(
        environment
    )

    save_strategy(
        strategy
    )

    # ========================================================
    # SUMMARY
    # ========================================================

    print("\n" + "=" * 70)
    print("MEMBER 5 COMPLETED SUCCESSFULLY")
    print("=" * 70)

    print(
        f"Emitters processed: "
        f"{len(strategy)}"
    )

    if len(strategy) > 0:

        print("\nTop scan priorities:")

        columns = [
            "scan_order",
            "emitter_id",
            "threat_level",
            "threat_score",
            "scan_action",
        ]

        columns = [
            column
            for column in columns
            if column in strategy.columns
        ]

        print(
            strategy[columns]
            .head(10)
            .to_string(index=False)
        )


if __name__ == "__main__":
    main()