import numpy as np
import pandas as pd

from src.features import (
    calculate_pri,
    extract_emitter_features
)

from src.signal_analysis import (
    build_member2_output
)


def sample_data():

    return pd.DataFrame({

        "ToA": [
            0,
            10,
            20,
            30,
            100,
            110,
            120,
            130
        ],

        "Frequency": [
            2400,
            2400,
            2401,
            2400,
            2500,
            2500,
            2501,
            2500
        ],

        "PulseWidth": [
            2,
            2,
            2,
            2,
            5,
            5,
            5,
            5
        ],

        "AoA": [
            20,
            21,
            20,
            19,
            40,
            41,
            40,
            39
        ],

        "Amplitude": [
            10,
            11,
            10,
            10,
            20,
            21,
            20,
            20
        ],

        "label": [
            101,
            101,
            101,
            101,
            205,
            205,
            205,
            205
        ]
    })


def test_pri():

    toa = [
        0,
        10,
        20,
        30
    ]

    pri = calculate_pri(toa)

    assert np.allclose(
        pri,
        [10, 10, 10]
    )


def test_dynamic_labels():

    df = sample_data()

    result = extract_emitter_features(
        df
    )

    assert len(result) == 2

    assert set(
        result["emitter_id"]
    ) == {101, 205}


def test_member2_output():

    df = sample_data()

    result = build_member2_output(
        df
    )

    assert len(result) == 2

    required = [
        "frequency_mean_mhz",
        "pri_mean",
        "pw_mean_us",
        "aoa_mean_deg",
        "amplitude_mean",
        "confidence"
    ]

    for column in required:

        assert column in result.columns