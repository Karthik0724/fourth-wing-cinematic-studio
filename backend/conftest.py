# backend/conftest.py
# Ensures all relative paths in config.py resolve from the project root,
# regardless of which directory pytest is invoked from.
import os
from pathlib import Path

os.chdir(Path(__file__).parent.parent)
