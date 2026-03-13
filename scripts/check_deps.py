# scripts/check_deps.py
# Verifies all dependencies are installed and functional before running the pipeline.
# Usage: python scripts/check_deps.py

import sys
import subprocess
import importlib

PYTHON_PACKAGES = [
    ("fastapi",             "fastapi"),
    ("uvicorn",             "uvicorn"),
    ("pydantic",            "pydantic"),
    ("pydantic_settings",   "pydantic_settings"),
    ("google.generativeai", "google-generativeai"),
    ("gradio_client",       "gradio_client"),
    ("edge_tts",            "edge-tts"),
    ("moviepy.editor",      "moviepy"),
    ("PIL",                 "Pillow"),
    ("aiofiles",            "aiofiles"),
    ("dotenv",              "python-dotenv"),
    ("structlog",           "structlog"),
    ("numpy",               "numpy"),
    ("httpx",               "httpx"),
    ("pytest",              "pytest"),
]

SYSTEM_COMMANDS = [
    ("ffmpeg", ["-version"]),
    ("git",    ["--version"]),
]

ok = True

print("── Python packages ─────────────────────────────────")
for module, pkg_name in PYTHON_PACKAGES:
    try:
        importlib.import_module(module)
        print(f"  ✅  {pkg_name}")
    except ImportError as e:
        print(f"  ❌  {pkg_name}  —  {e}")
        ok = False

print("\n── System commands ─────────────────────────────────")
for cmd, args in SYSTEM_COMMANDS:
    try:
        result = subprocess.run(
            [cmd] + args,
            capture_output=True, text=True, check=True
        )
        version_line = result.stdout.splitlines()[0] if result.stdout else result.stderr.splitlines()[0]
        print(f"  ✅  {cmd}  —  {version_line}")
    except (subprocess.CalledProcessError, FileNotFoundError) as e:
        print(f"  ❌  {cmd}  —  not found or failed")
        ok = False

print()
if ok:
    print("✅  All dependencies OK. Ready to run the pipeline.")
else:
    print("❌  Some dependencies are missing. Run: pip install -r requirements.txt")
    sys.exit(1)
