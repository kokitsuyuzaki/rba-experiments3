"""Locations used by the analysis scripts. Override with the environment variables RBA3_REPO and RBA3_DATA_ROOT."""
import os
from pathlib import Path
REPO = Path(os.environ.get("RBA3_REPO", Path(__file__).resolve().parents[1]))
DATA = Path(os.environ.get("RBA3_DATA_ROOT", "/data/rba3"))
TABLES = REPO / "results" / "tables"
PLOT = REPO / "results" / "plot_data"
