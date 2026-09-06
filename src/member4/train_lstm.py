from pathlib import Path
import json

import joblib
import numpy as np
import pandas as pd
import tensorflow as tf

from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
)

from lstm_dataset import (
    build_split_sequences,
    fit_scalers,
    transform_sequences,
)

from lstm_model import build_lstm_model


# ============================================================
# PROJECT PATHS
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = (
    PROJECT_ROOT
    / "outputs"
    / "member3"
    / "processed"
    / "emitter_sequences.csv"
)

OUTPUT_DIR = (
    PROJECT_ROOT
    / "outputs"
    / "member4"
    / "lstm"
)

MODEL_FILE = OUTPUT_DIR / "lstm_pri_model_v2.keras"
FEATURE_SCALER_FILE = OUTPUT_DIR / "feature_scaler_v2.pkl"
TARGET_SCALER_FILE = OUTPUT_DIR / "target_scaler_v2.pkl"
HISTORY_FILE = OUTPUT_DIR / "training_history_v2.csv"
TEST_PREDICTIONS_FILE = OUTPUT_DIR / "test_predictions_v2.csv"
PER_EMITTER_FILE = OUTPUT_DIR / "per_emitter_metrics_v2.csv"
METRICS_FILE = OUTPUT_DIR / "test_metrics_v2.json"


# ============================================================
# TRAINING CONFIGURATION
# ============================================================

SEQUENCE_LENGTH = 10

TRAIN_RATIO = 0.70
VALIDATION_RATIO = 0.15
TEST_RATIO = 0.15

EPOCHS = 50
BATCH_SIZE = 64


# ============================================================
# METRIC FUNCTION
# ============================================================

def calculate_metrics(actual, predicted):
    actual = np.asarray(
        actual,
        dtype=np.float64
    )

    predicted = np.asarray(
        predicted,
        dtype=np.float64
    )

    mae = mean_absolute_error(
        actual,
        predicted
    )

    mse = mean_squared_error(
        actual,
        predicted
    )

    rmse = np.sqrt(mse)

    return {
        "mae": float(mae),
        "mse": float(mse),
        "rmse": float(rmse),
    }


# ============================================================
# CONVERT MODEL OUTPUT BACK TO ORIGINAL PRI
# ============================================================

def inverse_log_target(
    scaled_prediction,
    target_scaler
):
    """
    Model output:
        scaled log1p(PRI)

    Step 1:
        inverse RobustScaler

    Step 2:
        expm1()

    Result:
        original PRI
    """

    scaled_prediction = np.asarray(
        scaled_prediction,
        dtype=np.float64
    ).reshape(-1, 1)

    log_pri = target_scaler.inverse_transform(
        scaled_prediction
    ).reshape(-1)

    pri = np.expm1(
        log_pri
    )

    # PRI cannot be negative.
    pri = np.maximum(
        pri,
        0.0
    )

    return pri


# ============================================================
# RECOVER ORIGINAL PRI FROM SCALED INPUT
# ============================================================

def recover_last_pri(
    X_scaled,
    feature_scaler
):
    """
    Recover the last observed emitter_pri
    from the last timestep of each test window.
    """

    number_of_samples = X_scaled.shape[0]
    number_of_features = X_scaled.shape[2]

    last_step_scaled = X_scaled[:, -1, :]

    last_step_original = (
        feature_scaler.inverse_transform(
            last_step_scaled
        )
    )

    last_pri = last_step_original[:, -1]

    last_pri = np.maximum(
        last_pri,
        0.0
    )

    return last_pri


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 70)
    print("MEMBER 4 - LSTM v2 TRAINING")
    print("=" * 70)

    # --------------------------------------------------------
    # Check input
    # --------------------------------------------------------

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"\nInput file not found:\n{INPUT_FILE}"
        )

    # --------------------------------------------------------
    # Load Member 3 output
    # --------------------------------------------------------

    print(
        f"\nLoading:\n{INPUT_FILE}"
    )

    df = pd.read_csv(
        INPUT_FILE
    )

    print(
        f"Input rows: {len(df)}"
    )

    if "emitter_id" in df.columns:
        print(
            f"Unique emitters: "
            f"{df['emitter_id'].nunique()}"
        )

    if "sequence_id" in df.columns:
        print(
            f"Unique sequences: "
            f"{df['sequence_id'].nunique()}"
        )

    # --------------------------------------------------------
    # Build temporal train/validation/test datasets
    # --------------------------------------------------------

    print(
        "\nBuilding temporal sequences..."
    )

    (
        X_train,
        y_train,
        train_meta,

        X_val,
        y_val,
        val_meta,

        X_test,
        y_test,
        test_meta,

    ) = build_split_sequences(
        df,

        sequence_length=SEQUENCE_LENGTH,

        train_ratio=TRAIN_RATIO,

        validation_ratio=VALIDATION_RATIO,

        test_ratio=TEST_RATIO,
    )

    print(
        "\nDataset shapes:"
    )

    print(
        f"X_train: {X_train.shape}"
    )

    print(
        f"y_train: {y_train.shape}"
    )

    print(
        f"X_val:   {X_val.shape}"
    )

    print(
        f"y_val:   {y_val.shape}"
    )

    print(
        f"X_test:  {X_test.shape}"
    )

    print(
        f"y_test:  {y_test.shape}"
    )

    # --------------------------------------------------------
    # Fit scalers ONLY using training data
    # --------------------------------------------------------

    print(
        "\nFitting scalers using training data..."
    )

    (
        feature_scaler,
        target_scaler
    ) = fit_scalers(
        X_train,
        y_train
    )

    # --------------------------------------------------------
    # Scale train/validation/test
    # --------------------------------------------------------

    (
        X_train_scaled,
        y_train_scaled
    ) = transform_sequences(
        X_train,
        y_train,
        feature_scaler,
        target_scaler
    )

    (
        X_val_scaled,
        y_val_scaled
    ) = transform_sequences(
        X_val,
        y_val,
        feature_scaler,
        target_scaler
    )

    (
        X_test_scaled,
        y_test_scaled
    ) = transform_sequences(
        X_test,
        y_test,
        feature_scaler,
        target_scaler
    )

    # --------------------------------------------------------
    # Build LSTM
    # --------------------------------------------------------

    print(
        "\nBuilding LSTM model..."
    )

    model = build_lstm_model(
        sequence_length=X_train_scaled.shape[1],

        number_of_features=X_train_scaled.shape[2],
    )

    print(
        "\nModel architecture:"
    )

    model.summary()

    # --------------------------------------------------------
    # Callbacks
    # --------------------------------------------------------

    callbacks = [

        tf.keras.callbacks.EarlyStopping(
            monitor="val_loss",
            patience=8,
            restore_best_weights=True,
        ),

        tf.keras.callbacks.ReduceLROnPlateau(
            monitor="val_loss",
            factor=0.5,
            patience=4,
            min_lr=1e-6,
        ),
    ]

    # --------------------------------------------------------
    # Train
    # --------------------------------------------------------

    print(
        "\nStarting LSTM v2 training..."
    )

    history = model.fit(

        X_train_scaled,

        y_train_scaled,

        validation_data=(
            X_val_scaled,
            y_val_scaled,
        ),

        epochs=EPOCHS,

        batch_size=BATCH_SIZE,

        callbacks=callbacks,

        verbose=1,
    )

    # --------------------------------------------------------
    # Create output directory
    # --------------------------------------------------------

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    # --------------------------------------------------------
    # Save model
    # --------------------------------------------------------

    model.save(
        MODEL_FILE
    )

    print(
        f"\nSaved model:\n{MODEL_FILE}"
    )

    # --------------------------------------------------------
    # Save scalers
    # --------------------------------------------------------

    joblib.dump(
        feature_scaler,
        FEATURE_SCALER_FILE
    )

    joblib.dump(
        target_scaler,
        TARGET_SCALER_FILE
    )

    print(
        f"Saved feature scaler:\n"
        f"{FEATURE_SCALER_FILE}"
    )

    print(
        f"Saved target scaler:\n"
        f"{TARGET_SCALER_FILE}"
    )

    # --------------------------------------------------------
    # Save training history
    # --------------------------------------------------------

    history_df = pd.DataFrame(
        history.history
    )

    history_df.to_csv(
        HISTORY_FILE,
        index=False
    )

    print(
        f"Saved training history:\n"
        f"{HISTORY_FILE}"
    )

    # ========================================================
    # TEST PREDICTIONS
    # ========================================================

    print(
        "\nGenerating LSTM test predictions..."
    )

    predictions_scaled = model.predict(
        X_test_scaled,
        verbose=0
    ).reshape(-1)

    # Convert:
    #
    # scaled log1p(PRI)
    #
    # back to:
    #
    # original PRI

    predictions = inverse_log_target(
        predictions_scaled,
        target_scaler
    )

    # Actual y_test is already:
    #
    # log1p(PRI)
    #
    # Convert it back to original PRI.

    actual_pri = np.expm1(
        y_test
    )

    actual_pri = np.maximum(
        actual_pri,
        0.0
    )

    # ========================================================
    # LSTM METRICS
    # ========================================================

    lstm_metrics = calculate_metrics(
        actual_pri,
        predictions
    )

    print(
        "\n" + "=" * 70
    )

    print(
        "LSTM v2 TEST RESULTS"
    )

    print(
        "=" * 70
    )

    print(
        f"MAE:  {lstm_metrics['mae']:.4f}"
    )

    print(
        f"MSE:  {lstm_metrics['mse']:.4f}"
    )

    print(
        f"RMSE: {lstm_metrics['rmse']:.4f}"
    )

    # ========================================================
    # NAIVE BASELINE
    #
    # Predict:
    #
    # next PRI = last observed PRI
    #
    # ========================================================

    print(
        "\nCalculating naive baseline..."
    )

    naive_predictions = recover_last_pri(
        X_test_scaled,
        feature_scaler
    )

    naive_metrics = calculate_metrics(
        actual_pri,
        naive_predictions
    )

    print(
        "\n" + "=" * 70
    )

    print(
        "NAIVE BASELINE TEST RESULTS"
    )

    print(
        "=" * 70
    )

    print(
        f"MAE:  {naive_metrics['mae']:.4f}"
    )

    print(
        f"MSE:  {naive_metrics['mse']:.4f}"
    )

    print(
        f"RMSE: {naive_metrics['rmse']:.4f}"
    )

    # ========================================================
    # LSTM VS BASELINE
    # ========================================================

    if naive_metrics["mae"] > 0:

        mae_improvement = (
            (
                naive_metrics["mae"]
                - lstm_metrics["mae"]
            )
            / naive_metrics["mae"]
        ) * 100.0

    else:

        mae_improvement = 0.0

    if naive_metrics["rmse"] > 0:

        rmse_improvement = (
            (
                naive_metrics["rmse"]
                - lstm_metrics["rmse"]
            )
            / naive_metrics["rmse"]
        ) * 100.0

    else:

        rmse_improvement = 0.0

    print(
        "\n" + "=" * 70
    )

    print(
        "LSTM VS NAIVE BASELINE"
    )

    print(
        "=" * 70
    )

    print(
        f"MAE improvement:  "
        f"{mae_improvement:.2f}%"
    )

    print(
        f"RMSE improvement: "
        f"{rmse_improvement:.2f}%"
    )

    # ========================================================
    # SAVE TEST PREDICTIONS
    # ========================================================

    prediction_df = test_meta.copy()

    prediction_df["actual_pri"] = (
        actual_pri
    )

    prediction_df["predicted_pri"] = (
        predictions
    )

    prediction_df["naive_predicted_pri"] = (
        naive_predictions
    )

    prediction_df["absolute_error"] = (
        np.abs(
            actual_pri
            - predictions
        )
    )

    prediction_df[
        "naive_absolute_error"
    ] = (
        np.abs(
            actual_pri
            - naive_predictions
        )
    )

    prediction_df.to_csv(
        TEST_PREDICTIONS_FILE,
        index=False
    )

    print(
        f"\nSaved test predictions:\n"
        f"{TEST_PREDICTIONS_FILE}"
    )

    # ========================================================
    # PER-EMITTER METRICS
    # ========================================================

    print(
        "\nCalculating per-emitter metrics..."
    )

    per_emitter_rows = []

    for emitter_id, group in prediction_df.groupby(
        "emitter_id"
    ):

        actual = group[
            "actual_pri"
        ].to_numpy()

        predicted = group[
            "predicted_pri"
        ].to_numpy()

        naive = group[
            "naive_predicted_pri"
        ].to_numpy()

        lstm_result = calculate_metrics(
            actual,
            predicted
        )

        naive_result = calculate_metrics(
            actual,
            naive
        )

        per_emitter_rows.append(
            {
                "emitter_id": emitter_id,

                "test_samples":
                    int(len(group)),

                "lstm_mae":
                    lstm_result["mae"],

                "lstm_rmse":
                    lstm_result["rmse"],

                "naive_mae":
                    naive_result["mae"],

                "naive_rmse":
                    naive_result["rmse"],
            }
        )

    per_emitter_df = pd.DataFrame(
        per_emitter_rows
    )

    per_emitter_df.to_csv(
        PER_EMITTER_FILE,
        index=False
    )

    print(
        f"Saved per-emitter metrics:\n"
        f"{PER_EMITTER_FILE}"
    )

    # ========================================================
    # SAVE FINAL METRICS
    # ========================================================

    metrics = {

        "model":
            "LSTM_v2",

        "target":
            "log1p(emitter_pri)",

        "target_inverse":
            "expm1",

        "sequence_length":
            SEQUENCE_LENGTH,

        "train_ratio":
            TRAIN_RATIO,

        "validation_ratio":
            VALIDATION_RATIO,

        "test_ratio":
            TEST_RATIO,

        "epochs":
            EPOCHS,

        "batch_size":
            BATCH_SIZE,

        "training_samples":
            int(len(X_train)),

        "validation_samples":
            int(len(X_val)),

        "test_samples":
            int(len(X_test)),

        "number_of_features":
            int(X_train.shape[2]),

        "lstm_mae":
            lstm_metrics["mae"],

        "lstm_mse":
            lstm_metrics["mse"],

        "lstm_rmse":
            lstm_metrics["rmse"],

        "naive_mae":
            naive_metrics["mae"],

        "naive_mse":
            naive_metrics["mse"],

        "naive_rmse":
            naive_metrics["rmse"],

        "mae_improvement_percent":
            float(mae_improvement),

        "rmse_improvement_percent":
            float(rmse_improvement),
    }

    with open(
        METRICS_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            metrics,
            file,
            indent=4
        )

    print(
        f"Saved final metrics:\n"
        f"{METRICS_FILE}"
    )

    # ========================================================
    # FINAL MESSAGE
    # ========================================================

    print(
        "\n" + "=" * 70
    )

    print(
        "LSTM v2 TRAINING COMPLETED SUCCESSFULLY"
    )

    print(
        "=" * 70
    )


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":
    main()

