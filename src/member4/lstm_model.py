import tensorflow as tf
from tensorflow.keras import layers, models


# =========================================================
# MEMBER 4 - LSTM MODEL
# =========================================================


def build_lstm_model(
    sequence_length,
    number_of_features
):
    """
    Build an LSTM model for next-step PRI prediction.

    The model receives:

        [batch, sequence_length, number_of_features]

    and predicts:

        next emitter PRI
    """

    model = models.Sequential(
        [
            layers.Input(
                shape=(
                    sequence_length,
                    number_of_features
                )
            ),

            layers.LSTM(
                64,
                return_sequences=True
            ),

            layers.Dropout(
                0.20
            ),

            layers.LSTM(
                32
            ),

            layers.Dropout(
                0.20
            ),

            layers.Dense(
                16,
                activation="relu"
            ),

            layers.Dense(
                1
            ),
        ]
    )

    model.compile(
        optimizer=tf.keras.optimizers.Adam(
            learning_rate=0.001
        ),
        loss="mse",
        metrics=[
            tf.keras.metrics.MeanAbsoluteError(
                name="mae"
            )
        ]
    )

    return model