"""Backward-compatible entry point for the original verification command."""
from pathlib import Path
import runpy

if __name__ == "__main__":
    runpy.run_path(str(Path(__file__).parent / "scripts/verify_results.py"), run_name="__main__")
