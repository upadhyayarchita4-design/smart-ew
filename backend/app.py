from pathlib import Path
import pandas as pd

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware


PROJECT_ROOT = Path(__file__).resolve().parents[1]

STRATEGY_FILE = (
    PROJECT_ROOT
    / "outputs"
    / "member5"
    / "processed"
    / "scan_strategy.csv"
)

THREAT_FILE = (
    PROJECT_ROOT
    / "outputs"
    / "member5"
    / "processed"
    / "threat_assessment.csv"
)


app = FastAPI(
    title="Smart EW Scan Strategy API",
    version="1.0.0",
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def load_csv(path):
    if not path.exists():
        raise HTTPException(
            status_code=404,
            detail=f"Data file not found: {path}",
        )

    return pd.read_csv(path)


@app.get("/")
def root():
    return {
        "project": "Smart EW Scan Strategy",
        "status": "running",
    }


@app.get("/api/emitters")
def get_emitters():

    df = load_csv(
        STRATEGY_FILE
    )

    df = df.where(
        pd.notna(df),
        None,
    )

    return {
        "count": len(df),
        "emitters": df.to_dict(
            orient="records"
        ),
    }


@app.get("/api/threats")
def get_threats():

    df = load_csv(
        THREAT_FILE
    )

    df = df.where(
        pd.notna(df),
        None,
    )

    return {
        "count": len(df),
        "threats": df.to_dict(
            orient="records"
        ),
    }


@app.get("/api/emitter/{emitter_id}")
def get_emitter(emitter_id: str):

    df = load_csv(
        STRATEGY_FILE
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

    row = row.where(
        pd.notna(row),
        None,
    )

    return row.to_dict()


@app.get("/api/scan/next")
def get_next_scan():

    df = load_csv(
        STRATEGY_FILE
    )

    if df.empty:
        raise HTTPException(
            status_code=404,
            detail="No scan strategy available",
        )

    row = df.sort_values(
        "scan_order"
    ).iloc[0]

    row = row.where(
        pd.notna(row),
        None,
    )

    return {
        "next_scan": row.to_dict()
    }


@app.get("/api/health")
def health():

    return {
        "status": "healthy",
        "strategy_available":
            STRATEGY_FILE.exists(),
        "threat_data_available":
            THREAT_FILE.exists(),
    }