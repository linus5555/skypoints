"""Build the entire SkyPoints warehouse from the source files.

Usage:
    python run_pipeline.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
from skypoints.pipeline import run_pipeline

if __name__ == "__main__":
    run_pipeline()
    print("\nPipeline complete. Warehouse built in skypoints.duckdb")