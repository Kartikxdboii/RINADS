"""
RINADS - FastAPI Backend Server
================================

WHAT IS A REST API?
    REST (Representational State Transfer) is a way for different programs
    to communicate over the internet using standard HTTP methods:

    GET  = "Give me information"      (like visiting a webpage)
    POST = "Here's data, process it"  (like submitting a form)

    In RINADS, the React dashboard sends network flow data to our API,
    and the API responds with "attack" or "normal" — in real-time.

ENDPOINTS:
    GET  /health     → "Is the server running?" (health check)
    GET  /stats      → Model info, performance metrics, uptime
    GET  /models     → Individual model details and weights
    POST /detect     → Submit flows → get attack/normal predictions
    POST /detect/batch → Submit many flows at once (CSV upload)

ARCHITECTURE:
    Browser/Dashboard
         │
    HTTP Request (JSON with flow features)
         │
    FastAPI Server (this file)
         │
    RINADSPipeline (loads 4 models, runs detection)
         │
    JSON Response {is_attack, confidence, attack_type, model_scores}

HOW TO RUN:
    cd d:\\RINADS
    python -m uvicorn api.server:app --reload --port 8000

    Then visit: http://localhost:8000/docs  (interactive API docs!)
"""

import os
import sys
import time
import subprocess
from collections import deque
from datetime import datetime
from typing import Any, Dict, List, Optional

import numpy as np
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

# Add parent directory to path for pipeline import
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pipeline.detection_pipeline import RINADSPipeline

# ============================================================
# APP CONFIGURATION
# ============================================================

app = FastAPI(
    title="RINADS API",
    description=(
        "Recursive Intelligence Network Anomaly Detection System. "
        "4-pass detection pipeline: Isolation Forest → LSTM → GNN → Random Forest"
    ),
    version="1.0.0",
    docs_url="/docs",       # Swagger UI at /docs
    redoc_url="/redoc",     # ReDoc at /redoc
)

# CORS — allow the React dashboard to talk to this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],          # In production, restrict to dashboard URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================
# GLOBAL STATE
# ============================================================

pipeline: Optional[RINADSPipeline] = None
server_start_time = datetime.now()
detection_count = 0
attack_count = 0

# Simulation state — stores results pushed by simulate_attacks.py
simulation_scenarios: List[Dict[str, Any]] = []
simulation_live_flows: deque = deque(maxlen=100)

# Script runner state — tracks background processes
running_processes: Dict[str, Dict[str, Any]] = {}
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VENV_PYTHON = os.path.join(PROJECT_ROOT, "venv", "Scripts", "python.exe")
ALLOWED_SCRIPTS = {
    "simulate": "scripts/simulate_attacks.py",
    "capture": "scripts/live_capture.py",
    "syn_flood": "scripts/attacks/syn_flood.py",
    "port_scan": "scripts/attacks/port_scan.py",
    "ssh_brute": "scripts/attacks/ssh_brute.py",
    "normal_traffic": "scripts/attacks/normal_traffic.py",
}


# ============================================================
# PYDANTIC MODELS (Request/Response schemas)
# ============================================================

class FlowFeatures(BaseModel):
    """
    A single network flow represented by 78 numerical features.
    In a real deployment, these come from CICFlowMeter or similar.
    """
    features: List[float] = Field(
        ...,
        description="List of 78 numerical features for one network flow",
        min_length=78,
        max_length=78,
    )


class BatchFlowRequest(BaseModel):
    """Multiple flows for batch detection."""
    flows: List[FlowFeatures] = Field(
        ...,
        description="List of flows to analyze",
        min_length=1,
    )


class DetectionResult(BaseModel):
    """Result for a single flow."""
    is_attack: bool
    confidence: float
    attack_type: str
    scores: dict


class BatchDetectionResponse(BaseModel):
    """Response for batch detection."""
    total_flows: int
    attacks_detected: int
    normal_flows: int
    attack_ratio: float
    processing_time_ms: float
    results: List[DetectionResult]


class HealthResponse(BaseModel):
    status: str
    uptime_seconds: float
    models_loaded: bool
    version: str


class StatsResponse(BaseModel):
    total_detections: int
    total_attacks: int
    attack_ratio: float
    uptime_seconds: float
    models: dict


# ============================================================
# STARTUP EVENT
# ============================================================

@app.on_event("startup")
async def load_pipeline():
    """Load all ML models when the server starts."""
    global pipeline
    print("\n" + "=" * 50)
    print("  RINADS API Server Starting...")
    print("=" * 50)
    pipeline = RINADSPipeline()
    pipeline.load_models()
    print("=" * 50)
    print("  API Ready! Visit http://localhost:8000/docs")
    print("=" * 50 + "\n")


# ============================================================
# ENDPOINTS
# ============================================================

@app.get("/health", response_model=HealthResponse, tags=["System"])
async def health_check():
    """
    Health check endpoint.

    Returns server status, uptime, and whether models are loaded.
    Used by monitoring tools and the dashboard to verify the
    backend is running.
    """
    uptime = (datetime.now() - server_start_time).total_seconds()
    return HealthResponse(
        status="healthy" if pipeline else "loading",
        uptime_seconds=round(uptime, 1),
        models_loaded=pipeline is not None,
        version="1.0.0",
    )


@app.get("/stats", response_model=StatsResponse, tags=["System"])
async def get_stats():
    """
    Server statistics.

    Returns total detections processed, attack counts, and
    per-model information. Used by the dashboard for the
    overview panel.
    """
    uptime = (datetime.now() - server_start_time).total_seconds()
    return StatsResponse(
        total_detections=detection_count,
        total_attacks=attack_count,
        attack_ratio=round(attack_count / max(detection_count, 1), 4),
        uptime_seconds=round(uptime, 1),
        models={
            "isolation_forest": {
                "type": "Unsupervised",
                "accuracy": "81.6%",
                "weight": 0.10,
                "role": "Fast statistical screening"
            },
            "lstm_attention": {
                "type": "Deep Learning (RNN)",
                "accuracy": "97.9%",
                "weight": 0.25,
                "role": "Temporal pattern detection"
            },
            "gnn_gat": {
                "type": "Deep Learning (Graph)",
                "accuracy": "98.4%",
                "weight": 0.30,
                "role": "Coordinated attack detection"
            },
            "random_forest": {
                "type": "Supervised (Ensemble)",
                "accuracy": "99.3%",
                "weight": 0.35,
                "role": "Attack type classification"
            },
            "pipeline_combined": {
                "accuracy": "99.5%",
                "fpr": "0.05%",
                "roc_auc": "0.9999",
            },
        },
    )


@app.get("/models", tags=["System"])
async def get_models():
    """
    Model details and pipeline weights.

    Returns information about each model in the pipeline,
    including architecture details and contribution weights.
    """
    return {
        "pipeline_threshold": RINADSPipeline.THRESHOLD,
        "models": [
            {
                "pass": 1,
                "name": "Isolation Forest",
                "type": "Unsupervised Anomaly Detection",
                "parameters": "100 trees",
                "weight": RINADSPipeline.WEIGHTS["isolation_forest"],
                "accuracy": 0.816,
                "roc_auc": 0.73,
                "training_data": "1.76M flows",
            },
            {
                "pass": 2,
                "name": "LSTM + Attention",
                "type": "Recurrent Neural Network",
                "parameters": 72322,
                "weight": RINADSPipeline.WEIGHTS["lstm"],
                "accuracy": 0.979,
                "roc_auc": 0.9975,
                "training_data": "1.76M sequences (Azure ML)",
            },
            {
                "pass": 3,
                "name": "GNN (Graph Attention)",
                "type": "Graph Neural Network",
                "parameters": 15873,
                "weight": RINADSPipeline.WEIGHTS["gnn"],
                "accuracy": 0.984,
                "roc_auc": 0.9989,
                "training_data": "1.76M flows (Azure ML)",
            },
            {
                "pass": 4,
                "name": "Random Forest",
                "type": "Supervised Ensemble",
                "parameters": "200 trees, max_depth=30",
                "weight": RINADSPipeline.WEIGHTS["random_forest"],
                "accuracy": 0.993,
                "training_data": "1.76M flows (15 classes)",
            },
        ],
    }


@app.post("/detect", response_model=DetectionResult, tags=["Detection"])
async def detect_single(flow: FlowFeatures):
    """
    Detect anomaly in a SINGLE network flow.

    Runs the full 4-pass pipeline on one flow and returns:
    - is_attack: boolean
    - confidence: 0.0 to 1.0
    - attack_type: predicted category (e.g., "DDoS", "PortScan")
    - scores: per-model scores

    Note: For single flows, LSTM uses padding and GNN uses
    a single-node graph, which reduces their accuracy slightly.
    Batch detection (/detect/batch) is more accurate.
    """
    global detection_count, attack_count

    if pipeline is None:
        raise HTTPException(status_code=503, detail="Models still loading")

    X = np.array([flow.features], dtype=np.float32)
    results = pipeline.predict(X, verbose=False)

    is_attack = bool(results["is_attack"][0])
    detection_count += 1
    if is_attack:
        attack_count += 1

    return DetectionResult(
        is_attack=is_attack,
        confidence=round(float(results["final_scores"][0]), 4),
        attack_type=results["attack_types"][0],
        scores={
            "isolation_forest": round(float(results["per_model_scores"]["isolation_forest"][0]), 4),
            "lstm": round(float(results["per_model_scores"]["lstm"][0]), 4),
            "gnn": round(float(results["per_model_scores"]["gnn"][0]), 4),
            "random_forest": round(float(results["per_model_scores"]["random_forest"][0]), 4),
            "pipeline": round(float(results["final_scores"][0]), 4),
        },
    )


@app.post("/detect/batch", response_model=BatchDetectionResponse, tags=["Detection"])
async def detect_batch(request: BatchFlowRequest):
    """
    Detect anomalies in a BATCH of network flows.

    More accurate than single detection because:
    - LSTM can form proper sequences from consecutive flows
    - GNN can build meaningful graphs from the batch
    - Processing is parallelized and faster per-flow

    Send up to 1000 flows per batch for optimal performance.
    """
    global detection_count, attack_count

    if pipeline is None:
        raise HTTPException(status_code=503, detail="Models still loading")

    start_time = time.time()

    X = np.array([f.features for f in request.flows], dtype=np.float32)
    results = pipeline.predict(X, verbose=False)

    detection_results = []
    n_attacks = 0
    for i in range(len(X)):
        is_attack = bool(results["is_attack"][i])
        if is_attack:
            n_attacks += 1
        detection_results.append(DetectionResult(
            is_attack=is_attack,
            confidence=round(float(results["final_scores"][i]), 4),
            attack_type=results["attack_types"][i],
            scores={
                "isolation_forest": round(float(results["per_model_scores"]["isolation_forest"][i]), 4),
                "lstm": round(float(results["per_model_scores"]["lstm"][i]), 4),
                "gnn": round(float(results["per_model_scores"]["gnn"][i]), 4),
                "random_forest": round(float(results["per_model_scores"]["random_forest"][i]), 4),
                "pipeline": round(float(results["final_scores"][i]), 4),
            },
        ))

    elapsed_ms = (time.time() - start_time) * 1000
    detection_count += len(X)
    attack_count += n_attacks

    return BatchDetectionResponse(
        total_flows=len(X),
        attacks_detected=n_attacks,
        normal_flows=len(X) - n_attacks,
        attack_ratio=round(n_attacks / len(X), 4),
        processing_time_ms=round(elapsed_ms, 1),
        results=detection_results,
    )


# ============================================================
# SIMULATION ENDPOINTS (for professor demo)
# ============================================================

@app.post("/simulate/result", tags=["Simulation"])
async def receive_simulation_result(data: dict):
    """
    Receives results from simulate_attacks.py.
    The simulation script pushes each scenario's results here,
    and the dashboard polls /simulate/results to display them.
    """
    scenario_entry = {
        "scenario": data.get("scenario", "Unknown"),
        "total_flows": data.get("total_flows", 0),
        "attacks_detected": data.get("attacks_detected", 0),
        "processing_time_ms": data.get("processing_time_ms", 0),
        "timestamp": datetime.now().isoformat(),
    }
    simulation_scenarios.append(scenario_entry)

    # Push individual flow results into live feed
    for r in data.get("results", [])[:20]:  # Cap at 20 per scenario
        simulation_live_flows.appendleft({
            "time": datetime.now().strftime("%H:%M:%S"),
            "is_attack": r["is_attack"],
            "confidence": r["confidence"],
            "attack_type": r["attack_type"],
            "scores": r["scores"],
            "scenario": data.get("scenario", "Unknown"),
        })

    return {"status": "received", "scenarios_count": len(simulation_scenarios)}


@app.get("/simulate/results", tags=["Simulation"])
async def get_simulation_results():
    """
    Returns all simulation results for the dashboard.
    Dashboard polls this endpoint to show live simulation progress.
    """
    return {
        "scenarios": simulation_scenarios,
        "live_flows": list(simulation_live_flows),
        "total_scenarios": len(simulation_scenarios),
        "is_running": len(simulation_scenarios) > 0,
    }


@app.post("/simulate/clear", tags=["Simulation"])
async def clear_simulation():
    """Clear simulation state for a fresh run."""
    simulation_scenarios.clear()
    simulation_live_flows.clear()
    return {"status": "cleared"}


# ============================================================
# SCRIPT RUNNER ENDPOINTS
# ============================================================

class RunScriptRequest(BaseModel):
    """Request to run a script."""
    script: str = Field(..., description="Script key: simulate, capture, syn_flood, port_scan, ssh_brute, normal_traffic")
    target_ip: Optional[str] = Field(None, description="Target IP for attack scripts")


@app.post("/run/script", tags=["Runner"])
async def run_script(req: RunScriptRequest):
    """Launch a whitelisted script as a background process."""
    if req.script not in ALLOWED_SCRIPTS:
        raise HTTPException(400, f"Unknown script: {req.script}. Allowed: {list(ALLOWED_SCRIPTS.keys())}")

    # Stop existing instance if running
    if req.script in running_processes:
        proc = running_processes[req.script]["process"]
        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=3)
            except subprocess.TimeoutExpired:
                proc.kill()

    script_path = os.path.join(PROJECT_ROOT, ALLOWED_SCRIPTS[req.script])
    cmd = [VENV_PYTHON, script_path]

    # Add target_ip for attack scripts
    if req.target_ip and req.script in ("syn_flood", "port_scan", "ssh_brute"):
        cmd.append(req.target_ip)

    try:
        proc = subprocess.Popen(
            cmd,
            cwd=PROJECT_ROOT,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0,
            env={**os.environ, "PYTHONIOENCODING": "utf-8"},
        )
        running_processes[req.script] = {
            "process": proc,
            "pid": proc.pid,
            "started_at": datetime.now().isoformat(),
            "script": ALLOWED_SCRIPTS[req.script],
            "cmd": " ".join(cmd),
        }
        return {
            "status": "started",
            "script": req.script,
            "pid": proc.pid,
            "path": ALLOWED_SCRIPTS[req.script],
        }
    except Exception as e:
        raise HTTPException(500, f"Failed to start script: {str(e)}")


@app.get("/run/status", tags=["Runner"])
async def run_status():
    """Get status of all tracked processes."""
    statuses = {}
    for key, info in running_processes.items():
        proc = info["process"]
        rc = proc.poll()
        output_lines = []
        # Try to read available output (non-blocking)
        if proc.stdout and rc is not None:
            try:
                remaining = proc.stdout.read()
                if remaining:
                    output_lines = remaining.strip().split("\n")[-5:]  # last 5 lines
            except Exception:
                pass
        statuses[key] = {
            "running": rc is None,
            "pid": info["pid"],
            "script": info["script"],
            "started_at": info["started_at"],
            "return_code": rc,
            "last_output": output_lines,
        }
    return {"processes": statuses}


@app.post("/run/stop", tags=["Runner"])
async def run_stop(script: str):
    """Stop a running script."""
    if script not in running_processes:
        raise HTTPException(404, f"No process tracked for: {script}")

    proc = running_processes[script]["process"]
    if proc.poll() is None:
        proc.terminate()
        try:
            proc.wait(timeout=3)
        except subprocess.TimeoutExpired:
            proc.kill()
        return {"status": "stopped", "script": script}
    else:
        return {"status": "already_finished", "script": script, "return_code": proc.poll()}


@app.get("/", tags=["System"])
async def root():
    """Root endpoint — API info."""
    return {
        "name": "RINADS API",
        "description": "Recursive Intelligence Network Anomaly Detection System",
        "version": "1.0.0",
        "endpoints": {
            "docs": "/docs",
            "health": "/health",
            "stats": "/stats",
            "models": "/models",
            "detect": "POST /detect",
            "detect_batch": "POST /detect/batch",
            "simulate_result": "POST /simulate/result",
            "simulate_results": "GET /simulate/results",
            "simulate_clear": "POST /simulate/clear",
            "run_script": "POST /run/script",
            "run_status": "GET /run/status",
            "run_stop": "POST /run/stop",
        },
        "pipeline": {
            "models": 4,
            "accuracy": "99.5%",
            "fpr": "0.05%",
        },
    }
