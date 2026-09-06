import numpy as np
import pandas as pd

from sklearn.preprocessing import RobustScaler


FEATURE_COLUMNS = [
    "Frequency",
    "PulseWidth",
    "AoA",
    "Amplitude",
    "emitter_pri",
]

TARGET_COLUMN = "emitter_pri"


def validate_input(df):
    required = [
        "emitter_id",
        "sequence_id",
        "ToA",
        *FEATURE_COLUMNS,
    ]

    missing = [
        column for column in required
        if column not in df.columns
    ]

    if missing:
        raise ValueError(
            f"Missing required columns: {missing}"
        )


def clean_sequence(df):
    result = df.copy()

    for column in FEATURE_COLUMNS:
        result[column] = pd.to_numeric(
            result[column],
            errors="coerce"
        )

    result["ToA"] = pd.to_numeric(
        result["ToA"],
        errors="coerce"
    )

    result = result.replace(
        [np.inf, -np.inf],
        np.nan
    )

    result = result.dropna(
        subset=[
            "ToA",
            *FEATURE_COLUMNS
        ]
    )

    # PRI must be positive for log1p transformation
    result = result[
        result["emitter_pri"] > 0
    ].copy()

    result = result.sort_values(
        "ToA"
    )

    return result


def build_split_sequences(
    df,
    sequence_length=10,
    train_ratio=0.70,
    validation_ratio=0.15,
    test_ratio=0.15
):
    validate_input(df)

    total_ratio = (
        train_ratio
        + validation_ratio
        + test_ratio
    )

    if not np.isclose(
        total_ratio,
        1.0
    ):
        raise ValueError(
            "Train, validation and test "
            "ratios must sum to 1."
        )

    train_X = []
    train_y = []
    train_meta = []

    val_X = []
    val_y = []
    val_meta = []

    test_X = []
    test_y = []
    test_meta = []

    grouped = df.groupby(
        ["emitter_id", "sequence_id"],
        sort=False
    )

    for (
        emitter_id,
        sequence_id
    ), group in grouped:

        group = clean_sequence(group)

        if len(group) <= sequence_length:
            continue

        values = group[
            FEATURE_COLUMNS
        ].to_numpy(
            dtype=np.float32
        )

        targets = group[
            TARGET_COLUMN
        ].to_numpy(
            dtype=np.float32
        )

        # Log-transform target only
        log_targets = np.log1p(
            targets
        ).astype(np.float32)

        n = len(values)

        train_end = int(
            n * train_ratio
        )

        validation_end = int(
            n
            * (
                train_ratio
                + validation_ratio
            )
        )

        if train_end <= sequence_length:
            continue

        if validation_end <= train_end:
            continue

        if validation_end >= n:
            continue

        def add_windows(
            start_index,
            end_index,
            X_list,
            y_list,
            meta_list,
            split_name
        ):
            available = (
                end_index
                - start_index
            )

            if available <= sequence_length:
                return

            for local_start in range(
                0,
                available - sequence_length
            ):
                absolute_start = (
                    start_index
                    + local_start
                )

                absolute_end = (
                    absolute_start
                    + sequence_length
                )

                target_index = absolute_end

                X_list.append(
                    values[
                        absolute_start:
                        absolute_end
                    ]
                )

                # Target is log(1 + PRI)
                y_list.append(
                    log_targets[
                        target_index
                    ]
                )

                meta_list.append(
                    {
                        "emitter_id": emitter_id,
                        "sequence_id": sequence_id,
                        "target_index": target_index,
                        "split": split_name,
                    }
                )

        add_windows(
            0,
            train_end,
            train_X,
            train_y,
            train_meta,
            "train"
        )

        add_windows(
            train_end,
            validation_end,
            val_X,
            val_y,
            val_meta,
            "validation"
        )

        add_windows(
            validation_end,
            n,
            test_X,
            test_y,
            test_meta,
            "test"
        )

    if not train_X:
        raise ValueError(
            "No training sequences were created."
        )

    if not val_X:
        raise ValueError(
            "No validation sequences were created."
        )

    if not test_X:
        raise ValueError(
            "No test sequences were created."
        )

    return (
        np.asarray(
            train_X,
            dtype=np.float32
        ),
        np.asarray(
            train_y,
            dtype=np.float32
        ),
        pd.DataFrame(train_meta),

        np.asarray(
            val_X,
            dtype=np.float32
        ),
        np.asarray(
            val_y,
            dtype=np.float32
        ),
        pd.DataFrame(val_meta),

        np.asarray(
            test_X,
            dtype=np.float32
        ),
        np.asarray(
            test_y,
            dtype=np.float32
        ),
        pd.DataFrame(test_meta),
    )


def fit_scalers(
    X_train,
    y_train
):
    n_samples = X_train.shape[0]
    sequence_length = X_train.shape[1]
    n_features = X_train.shape[2]

    X_2d = X_train.reshape(
        n_samples
        * sequence_length,
        n_features
    )

    feature_scaler = RobustScaler()

    feature_scaler.fit(
        X_2d
    )

    target_scaler = RobustScaler()

    target_scaler.fit(
        y_train.reshape(-1, 1)
    )

    return (
        feature_scaler,
        target_scaler
    )


def transform_sequences(
    X,
    y,
    feature_scaler,
    target_scaler
):
    n_samples = X.shape[0]
    sequence_length = X.shape[1]
    n_features = X.shape[2]

    X_2d = X.reshape(
        n_samples
        * sequence_length,
        n_features
    )

    X_scaled = (
        feature_scaler.transform(
            X_2d
        )
    )

    X_scaled = X_scaled.reshape(
        n_samples,
        sequence_length,
        n_features
    )

    y_scaled = (
        target_scaler.transform(
            y.reshape(-1, 1)
        ).reshape(-1)
    )

    return (
        X_scaled.astype(
            np.float32
        ),
        y_scaled.astype(
            np.float32
        )
    )
    