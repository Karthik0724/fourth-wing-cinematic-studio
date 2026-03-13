# scripts/generate_demo.py
# Alias for run_pipeline with peter_rabbit defaults.
# Usage: python scripts/generate_demo.py

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from scripts.run_pipeline import run_pipeline  # type: ignore

if __name__ == "__main__":
    book_dir = Path(__file__).parent.parent / "demo_data" / "peter_rabbit"
    asyncio.run(run_pipeline(book_dir, "The Tale of Peter Rabbit"))
