from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
CHARTS = ROOT / "outputs" / "charts"
REPORTS = ROOT / "outputs" / "reports"
DB_PATH = ROOT / "data" / "retail.db"
SQL_DIR = ROOT / "sql"

for p in (RAW, PROCESSED, CHARTS, REPORTS):
    p.mkdir(parents=True, exist_ok=True)

SEED = 42
