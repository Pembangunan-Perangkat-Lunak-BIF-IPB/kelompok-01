"""Serve the built GenoPath SPA and API behind the existing DemoGate."""
from pathlib import Path

from app.demo import demo_app, read_demo_gate_config
from app.main import app as api

ROOT = Path(__file__).resolve().parents[1]
GATE_CONFIG = ROOT / ".runtime" / "gate.json"
DIST = ROOT / "frontend" / "dist"

config = read_demo_gate_config(GATE_CONFIG)
app = demo_app(api, DIST, config, config_path=GATE_CONFIG)
