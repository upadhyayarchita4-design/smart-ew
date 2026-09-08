from pathlib import Path
import numpy as np
import pandas as pd
import joblib
import tensorflow as tf


# ============================================================
# PROJECT PATHS
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

SEQUENCE_FILE = (
    PROJECT_ROOT
    / "outputs"
    / "member3"
    / "processed"
    / "emitter_sequences.csv"
)

STATE_DIR = (
    PROJECT_ROOT
    / "outputs"
    / "member4"
    / "processed"
)

LSTM_DIR = (
    PROJECT_ROOT
    / "outputs"
    / "member4"
    / "processed"
    / "lstm"
)

STATE_FILE = STATE_DIR / "emitter_state.csv"
SUMMARY_FILE = STATE_DIR / "emitter_state_summary.csv"

MODEL_FILE = LSTM_DIR / "lstm_pri_model_v2.keras"
FEATURE_SCALER_FILE = LSTM_DIR / "feature_scaler_v2.pkl"
TARGET_SCALER_FILE = LSTM_DIR / "target_scaler_v2.pkl"


# ============================================================
# LSTM SETTINGS
# ============================================================

SEQUENCE_LENGTH = 10

FEATURE_COLUMNS = [
    "Frequency",
    "PulseWidth",
    "AoA",
    "Amplitude",
    "emitter_pri",
]

TARGET_COLUMN = "emitter_pri"


# ============================================================
# VALIDATION
# ============================================================

def validate_files():
    required_files = [
        SEQUENCE_FILE,
        STATE_FILE,
        SUMMARY_FILE,
        MODEL_FILE,
        FEATURE_SCALER_FILE,
        TARGET_SCALER_FILE,
    ]

    for file_path in required_files:
        if not file_path.exists():
            raise FileNotFoundError(
                f"Required file not found:\n{file_path}"
            )


def validate_sequence_data(df):
    required_columns = [
        "emitter_id",
        "sequence_id",
        "ToA",
        *FEATURE_COLUMNS,
    ]

    missing = [
        column
        for column in required_columns
        if column not in df.columns
    ]

    if missing:
        raise ValueError(
            f"Missing columns in emitter_sequences.csv: {missing}"
        )


# ============================================================
# CLEAN DATA
# ============================================================

def clean_data(df):
    result = df.copy()

    numeric_columns = [
        "ToA",
        "Frequency",
        "PulseWidth",
        "AoA",
        "Amplitude",
        "emitter_pri",
    ]

    for column in numeric_columns:
        result[column] = pd.to_numeric(
            result[column],
            errors="coerce",
        )

    result = result.replace(
        [np.inf, -np.inf],
        np.nan,
    )

    result = result.dropna(
        subset=[
            "emitter_id",
            "sequence_id",
            "ToA",
            *FEATURE_COLUMNS,
        ]
    )

    result = result[
        result["emitter_pri"] > 0
    ].copy()

    result = result.sort_values(
        ["emitter_id", "ToA"]
    )

    return result


# ============================================================
# INVERSE TARGET TRANSFORMATION
# ============================================================

def inverse_log_target(
    scaled_prediction,
    target_scaler,
):
    scaled_prediction = np.asarray(
        scaled_prediction
    ).reshape(-1, 1)

    log_prediction = target_scaler.inverse_transform(
        scaled_prediction
    ).reshape(-1)

    prediction = np.expm1(log_prediction)

    prediction = np.clip(
        prediction,
        0,
        None,
    )

    return prediction


# ============================================================
# PREDICT NEXT PRI FOR ONE EMITTER
# ============================================================

def predict_emitter_pri(
    emitter_data,
    model,
    feature_scaler,
    target_scaler,
):
    """
    Use the latest sequence of an emitter to predict
    its next PRI.

    Returns:
        predicted_pri
        status
        sequence_id
        current_pri
        current_toa
    """

    emitter_data = emitter_data.sort_values("ToA")

    # --------------------------------------------------------
    # Select the latest sequence belonging to this emitter.
    # --------------------------------------------------------

    sequence_times = (
        emitter_data
        .groupby("sequence_id")["ToA"]
        .max()
        .sort_values()
    )

    latest_sequence_id = sequence_times.index[-1]

    latest_sequence = emitter_data[
        emitter_data["sequence_id"]
        == latest_sequence_id
    ].sort_values("ToA")

    if latest_sequence.empty:
        return (
            np.nan,
            "no_sequence",
            latest_sequence_id,
            np.nan,
            np.nan,
        )

    current_pri = float(
        latest_sequence[TARGET_COLUMN].iloc[-1]
    )

    current_toa = float(
        latest_sequence["ToA"].iloc[-1]
    )

    # --------------------------------------------------------
    # Need at least SEQUENCE_LENGTH observations.
    # --------------------------------------------------------

    if len(latest_sequence) < SEQUENCE_LENGTH:
        return (
            current_pri,
            "fallback_insufficient_history",
            latest_sequence_id,
            current_pri,
            current_toa,
        )

    # --------------------------------------------------------
    # Take the latest 10 observations.
    # --------------------------------------------------------

    window = latest_sequence[
        FEATURE_COLUMNS
    ].tail(SEQUENCE_LENGTH)

    X = window.to_numpy(
        dtype=np.float32
    )

    # --------------------------------------------------------
    # Apply the same feature scaler used during training.
    # --------------------------------------------------------

    X_scaled = feature_scaler.transform(
        X
    )

    X_scaled = X_scaled.reshape(
        1,
        SEQUENCE_LENGTH,
        len(FEATURE_COLUMNS),
    )

    # --------------------------------------------------------
    # LSTM prediction.
    # --------------------------------------------------------

    scaled_prediction = model.predict(
        X_scaled,
        verbose=0,
    )

    predicted_pri = inverse_log_target(
        scaled_prediction,
        target_scaler,
    )[0]

    return (
        float(predicted_pri),
        "lstm_v2",
        latest_sequence_id,
        current_pri,
        current_toa,
    )


# ============================================================
# GENERATE PREDICTIONS FOR ALL EMITTERS
# ============================================================

def generate_predictions(
    df,
    model,
    feature_scaler,
    target_scaler,
):
    prediction_rows = []

    emitter_ids = (
        df["emitter_id"]
        .drop_duplicates()
        .tolist()
    )

    print(
        f"\nDiscovered emitters: {len(emitter_ids)}"
    )

    for emitter_id in emitter_ids:

        emitter_data = df[
            df["emitter_id"] == emitter_id
        ].copy()

        (
            predicted_pri,
            status,
            sequence_id,
            current_pri,
            current_toa,
        ) = predict_emitter_pri(
            emitter_data,
            model,
            feature_scaler,
            target_scaler,
        )

        prediction_rows.append(
            {
                "emitter_id": emitter_id,
                "sequence_id": sequence_id,
                "current_toa": current_toa,
                "current_pri": current_pri,
                "predicted_pri": predicted_pri,
                "lstm_prediction_status": status,
            }
        )

    return pd.DataFrame(
        prediction_rows
    )


# ============================================================
# UPDATE DETAILED EMITTER STATE
# ============================================================

def update_state_file(
    prediction_df,
):
    state_df = pd.read_csv(
        STATE_FILE
    )

    if "emitter_id" not in state_df.columns:
        raise ValueError(
            "emitter_state.csv does not contain emitter_id."
        )

    # Avoid duplicate columns if script is run again.
    columns_to_remove = [
        "current_pri",
        "predicted_pri",
        "lstm_prediction_status",
        "lstm_prediction_available",
    ]

    state_df = state_df.drop(
        columns=[
            column
            for column in columns_to_remove
            if column in state_df.columns
        ]
    )

    result = state_df.merge(
        prediction_df[
            [
                "emitter_id",
                "current_pri",
                "predicted_pri",
                "lstm_prediction_status",
            ]
        ],
        on="emitter_id",
        how="left",
    )

    result["lstm_prediction_available"] = (
        result["lstm_prediction_status"]
        == "lstm_v2"
    )

    result.to_csv(
        STATE_FILE,
        index=False,
    )

    return result


# ============================================================
# UPDATE SUMMARY FILE
# ============================================================

def update_summary_file(
    prediction_df,
):
    summary_df = pd.read_csv(
        SUMMARY_FILE
    )

    if "emitter_id" not in summary_df.columns:
        raise ValueError(
            "emitter_state_summary.csv does not contain emitter_id."
        )

    columns_to_remove = [
        "current_pri",
        "predicted_pri",
        "lstm_prediction_status",
        "lstm_prediction_available",
    ]

    summary_df = summary_df.drop(
        columns=[
            column
            for column in columns_to_remove
            if column in summary_df.columns
        ]
    )

    result = summary_df.merge(
        prediction_df[
            [
                "emitter_id",
                "current_pri",
                "predicted_pri",
                "lstm_prediction_status",
            ]
        ],
        on="emitter_id",
        how="left",
    )

    result["lstm_prediction_available"] = (
        result["lstm_prediction_status"]
        == "lstm_v2"
    )

    result.to_csv(
        SUMMARY_FILE,
        index=False,
    )

    return result


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 70)
    print("MEMBER 4 - UPDATE EMITTER STATE WITH LSTM v2")
    print("=" * 70)

    # --------------------------------------------------------
    # Check required files.
    # --------------------------------------------------------

    validate_files()

    print("\nRequired files found.")

    # --------------------------------------------------------
    # Load Member 3 emitter sequences.
    # --------------------------------------------------------

    print("\nLoading emitter sequences...")

    df = pd.read_csv(
        SEQUENCE_FILE
    )

    validate_sequence_data(df)

    df = clean_data(df)

    print(
        f"Rows after cleaning: {len(df)}"
    )

    print(
        f"Unique emitters: "
        f"{df['emitter_id'].nunique()}"
    )

    # --------------------------------------------------------
    # Load trained LSTM and scalers.
    # --------------------------------------------------------

    print("\nLoading LSTM v2...")

    model = tf.keras.models.load_model(
        MODEL_FILE
    )

    feature_scaler = joblib.load(
        FEATURE_SCALER_FILE
    )

    target_scaler = joblib.load(
        TARGET_SCALER_FILE
    )

    print("LSTM model loaded.")
    print("Feature scaler loaded.")
    print("Target scaler loaded.")

    # --------------------------------------------------------
    # Generate prediction for every emitter.
    # --------------------------------------------------------

    print(
        "\nGenerating predictions..."
    )

    prediction_df = generate_predictions(
        df,
        model,
        feature_scaler,
        target_scaler,
    )

    # --------------------------------------------------------
    # Update detailed state.
    # --------------------------------------------------------

    print(
        "\nUpdating emitter_state.csv..."
    )

    state_df = update_state_file(
        prediction_df
    )

    print(
        f"Saved: {STATE_FILE}"
    )

    # --------------------------------------------------------
    # Update summary.
    # --------------------------------------------------------

    print(
        "\nUpdating emitter_state_summary.csv..."
    )

    summary_df = update_summary_file(
        prediction_df
    )

    print(
        f"Saved: {SUMMARY_FILE}"
    )

    # --------------------------------------------------------
    # Print final statistics.
    # --------------------------------------------------------

    lstm_count = int(
        (
            prediction_df[
                "lstm_prediction_status"
            ]
            == "lstm_v2"
        ).sum()
    )

    fallback_count = int(
        (
            prediction_df[
                "lstm_prediction_status"
            ]
            != "lstm_v2"
        ).sum()
    )

    print("\n" + "=" * 70)
    print("MEMBER 4 EMITTER STATE UPDATE COMPLETED")
    print("=" * 70)

    print(
        f"Total emitters:       "
        f"{len(prediction_df)}"
    )

    print(
        f"LSTM predictions:     "
        f"{lstm_count}"
    )

    print(
        f"Fallback predictions: "
        f"{fallback_count}"
    )

    print("\nPrediction preview:")

    print(
        prediction_df.head(10).to_string(
            index=False
        )
    )

    print("\nFinal files:")

    print(
        STATE_FILE
    )

    print(
        SUMMARY_FILE
    )

    print("=" * 70)


if __name__ == "__main__":
    main()