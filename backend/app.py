from pathlib import Path
import json
import math

import pandas as pd

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware


# ============================================================
# PROJECT PATHS
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

MEMBER4_DIR = (
    PROJECT_ROOT
    / "outputs"
    / "member4"
    / "processed"
)

MEMBER5_DIR = (
    PROJECT_ROOT
    / "outputs"
    / "member5"
    / "processed"
)


# Member 5 files
STRATEGY_FILE = (
    MEMBER5_DIR
    / "scan_strategy.csv"
)

THREAT_FILE = (
    MEMBER5_DIR
    / "threat_assessment.csv"
)

SCAN_ENVIRONMENT_FILE = (
    MEMBER5_DIR
    / "scan_environment.csv"
)

VALIDATION_FILE = (
    MEMBER5_DIR
    / "validation_results.csv"
)


# Member 4 files
PERFORMANCE_FILE = (
    MEMBER4_DIR
    / "test_metrics_v2.json"
)

TRAINING_HISTORY_FILE = (
    MEMBER4_DIR
    / "training_history_v2.csv"
)

PREDICTIONS_FILE = (
    MEMBER4_DIR
    / "test_predictions_v2.csv"
)

PER_EMITTER_METRICS_FILE = (
    MEMBER4_DIR
    / "per_emitter_metrics_v2.csv"
)

EMITTER_STATE_FILE = (
    MEMBER4_DIR
    / "emitter_state.csv"
)

EMITTER_STATE_SUMMARY_FILE = (
    MEMBER4_DIR
    / "emitter_state_summary.csv"
)


# ============================================================
# FASTAPI APPLICATION
# ============================================================

app = FastAPI(
    title="Smart EW Scan Strategy API",
    version="2.0.0",
    description=(
        "Backend API for the Smart Electronic Warfare "
        "Scan Strategy dashboard."
    ),
)


# ============================================================
# CORS
# ============================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def load_csv(path: Path) -> pd.DataFrame:
    """
    Load a CSV file safely.
    """

    if not path.exists():
        raise HTTPException(
            status_code=404,
            detail=f"Data file not found: {path}",
        )

    try:
        return pd.read_csv(path)

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to read data file: {exc}",
        )


def clean_value(value):
    """
    Convert pandas/numpy values into JSON-safe values.
    """

    if value is None:
        return None

    try:
        if pd.isna(value):
            return None
    except (TypeError, ValueError):
        pass

    if hasattr(value, "item"):
        try:
            value = value.item()
        except Exception:
            pass

    if isinstance(value, float):
        if not math.isfinite(value):
            return None

    return value


def clean_records(df: pd.DataFrame):
    """
    Convert DataFrame rows into JSON-safe dictionaries.
    """

    records = df.to_dict(orient="records")

    cleaned = []

    for record in records:

        cleaned_record = {
            str(key): clean_value(value)
            for key, value in record.items()
        }

        cleaned.append(cleaned_record)

    return cleaned


def load_json(path: Path):
    """
    Load a JSON file safely.
    """

    if not path.exists():
        raise HTTPException(
            status_code=404,
            detail=f"Data file not found: {path}",
        )

    try:

        with open(
            path,
            "r",
            encoding="utf-8",
        ) as file:

            return json.load(file)

    except Exception as exc:

        raise HTTPException(
            status_code=500,
            detail=f"Unable to read JSON file: {exc}",
        )


def file_available(path: Path) -> bool:
    """
    Check whether a project output file exists.
    """

    return path.exists() and path.is_file()


# ============================================================
# ROOT
# ============================================================

@app.get("/")
def root():

    return {
        "project": "Smart EW Scan Strategy",
        "status": "running",
        "api_version": "2.0.0",
    }


# ============================================================
# HEALTH
# ============================================================

@app.get("/api/health")
def health():

    return {
        "status": "healthy",

        "strategy_available":
            file_available(STRATEGY_FILE),

        "threat_data_available":
            file_available(THREAT_FILE),

        "scan_environment_available":
            file_available(SCAN_ENVIRONMENT_FILE),

        "validation_available":
            file_available(VALIDATION_FILE),

        "performance_available":
            file_available(PERFORMANCE_FILE),

        "training_history_available":
            file_available(TRAINING_HISTORY_FILE),

        "predictions_available":
            file_available(PREDICTIONS_FILE),

        "emitter_state_available":
            file_available(EMITTER_STATE_FILE),
    }


# ============================================================
# OVERVIEW
# ============================================================

@app.get("/api/overview")
def get_overview():

    strategy_df = load_csv(STRATEGY_FILE)

    overview = {
        "total_records": int(len(strategy_df)),
        "total_emitters": 0,
        "high_threats": 0,
        "medium_threats": 0,
        "low_threats": 0,
        "strategy_available":
            file_available(STRATEGY_FILE),
        "threat_data_available":
            file_available(THREAT_FILE),
        "scan_environment_available":
            file_available(SCAN_ENVIRONMENT_FILE),
    }

    if "emitter_id" in strategy_df.columns:

        overview["total_emitters"] = int(
            strategy_df["emitter_id"].nunique()
        )

    if "threat_level" in strategy_df.columns:

        threat_levels = (
            strategy_df["threat_level"]
            .astype(str)
            .str.upper()
        )

        overview["high_threats"] = int(
            (threat_levels == "HIGH").sum()
        )

        overview["medium_threats"] = int(
            (threat_levels == "MEDIUM").sum()
        )

        overview["low_threats"] = int(
            (threat_levels == "LOW").sum()
        )

    return overview


# ============================================================
# ALL EMITTERS
# ============================================================

@app.get("/api/emitters")
def get_emitters():

    df = load_csv(STRATEGY_FILE)

    if "emitter_id" in df.columns:

        # Keep all discovered emitter IDs.
        # Nothing is hard-coded.
        df = df.drop_duplicates(
            subset=["emitter_id"],
            keep="first",
        )

    return {
        "count": len(df),
        "emitters": clean_records(df),
    }


# ============================================================
# SINGLE EMITTER
# ============================================================

@app.get("/api/emitter/{emitter_id}")
def get_emitter(emitter_id: str):

    df = load_csv(STRATEGY_FILE)

    if "emitter_id" not in df.columns:

        raise HTTPException(
            status_code=500,
            detail="emitter_id column not available",
        )

    matches = df[
        df["emitter_id"].astype(str)
        == str(emitter_id)
    ]

    if matches.empty:

        raise HTTPException(
            status_code=404,
            detail="Emitter not found",
        )

    row = matches.iloc[0]

    result = {
        str(key): clean_value(value)
        for key, value in row.to_dict().items()
    }

    return result


# ============================================================
# THREATS
# ============================================================

@app.get("/api/threats")
def get_threats():

    df = load_csv(THREAT_FILE)

    return {
        "count": len(df),
        "threats": clean_records(df),
    }


# ============================================================
# NEXT SCAN
# ============================================================

@app.get("/api/scan/next")
def get_next_scan():

    df = load_csv(STRATEGY_FILE)

    if df.empty:

        raise HTTPException(
            status_code=404,
            detail="No scan strategy available",
        )

    if "scan_order" not in df.columns:

        raise HTTPException(
            status_code=500,
            detail="scan_order column not available",
        )

    numeric_order = pd.to_numeric(
        df["scan_order"],
        errors="coerce",
    )

    valid_df = df.loc[
        numeric_order.notna()
    ].copy()

    if valid_df.empty:

        raise HTTPException(
            status_code=404,
            detail="No valid scan order available",
        )

    valid_df["_scan_order_numeric"] = pd.to_numeric(
        valid_df["scan_order"],
        errors="coerce",
    )

    row = valid_df.sort_values(
        "_scan_order_numeric"
    ).iloc[0]

    result = {
        str(key): clean_value(value)
        for key, value in row.drop(
            labels=["_scan_order_numeric"]
        ).to_dict().items()
    }

    return {
        "next_scan": result
    }


# ============================================================
# COMPLETE SCAN STRATEGY
# ============================================================

@app.get("/api/scan/strategy")
def get_scan_strategy():

    df = load_csv(SCAN_ENVIRONMENT_FILE)

    if "scan_order" in df.columns:

        df["_scan_order_numeric"] = pd.to_numeric(
            df["scan_order"],
            errors="coerce",
        )

        df = df.sort_values(
            "_scan_order_numeric",
            na_position="last",
        )

        df = df.drop(
            columns=["_scan_order_numeric"]
        )

    return {
        "count": len(df),
        "strategy": clean_records(df),
    }


# ============================================================
# PERFORMANCE
# ============================================================

@app.get("/api/performance")
def get_performance():

    metrics = load_json(PERFORMANCE_FILE)

    return metrics


# ============================================================
# ANALYTICS
# ============================================================

@app.get("/api/analytics")
def get_analytics():

    response = {
        "training_history": [],
        "predictions": [],
        "per_emitter_metrics": [],
        "training_history_available":
            file_available(TRAINING_HISTORY_FILE),
        "predictions_available":
            file_available(PREDICTIONS_FILE),
        "per_emitter_metrics_available":
            file_available(PER_EMITTER_METRICS_FILE),
    }

    # -----------------------------
    # Training history
    # -----------------------------

    if file_available(TRAINING_HISTORY_FILE):

        history_df = load_csv(
            TRAINING_HISTORY_FILE
        )

        response["training_history"] = (
            clean_records(history_df)
        )

    # -----------------------------
    # Test predictions
    # -----------------------------

    if file_available(PREDICTIONS_FILE):

        predictions_df = load_csv(
            PREDICTIONS_FILE
        )

        response["predictions"] = (
            clean_records(predictions_df)
        )

    # -----------------------------
    # Per-emitter metrics
    # -----------------------------

    if file_available(PER_EMITTER_METRICS_FILE):

        metrics_df = load_csv(
            PER_EMITTER_METRICS_FILE
        )

        response["per_emitter_metrics"] = (
            clean_records(metrics_df)
        )

    return response


# ============================================================
# SYSTEM INFORMATION
# ============================================================

@app.get("/api/system")
def get_system():

    files = {

        "strategy":
            STRATEGY_FILE,

        "threat_assessment":
            THREAT_FILE,

        "scan_environment":
            SCAN_ENVIRONMENT_FILE,

        "validation_results":
            VALIDATION_FILE,

        "performance":
            PERFORMANCE_FILE,

        "training_history":
            TRAINING_HISTORY_FILE,

        "predictions":
            PREDICTIONS_FILE,

        "per_emitter_metrics":
            PER_EMITTER_METRICS_FILE,

        "emitter_state":
            EMITTER_STATE_FILE,

        "emitter_state_summary":
            EMITTER_STATE_SUMMARY_FILE,
    }

    file_status = {}

    for name, path in files.items():

        file_status[name] = {
            "available": file_available(path)
        }

    return {
        "project": "Smart EW Scan Strategy",
        "api_status": "running",
        "files": file_status,
    }


# ============================================================
# OPTIONAL: EMITTER STATE
# ============================================================

@app.get("/api/emitter-state")
def get_emitter_state():

    if not file_available(
        EMITTER_STATE_SUMMARY_FILE
    ):

        raise HTTPException(
            status_code=404,
            detail="Emitter state summary not available",
        )

    df = load_csv(
        EMITTER_STATE_SUMMARY_FILE
    )

    return {
        "count": len(df),
        "states": clean_records(df),
    }


# ============================================================
# OPTIONAL: VALIDATION
# ============================================================

@app.get("/api/validation")
def get_validation():

    if not file_available(VALIDATION_FILE):

        raise HTTPException(
            status_code=404,
            detail="Validation results not available",
        )

    df = load_csv(VALIDATION_FILE)

    return {
        "count": len(df),
        "validation": clean_records(df),
    }