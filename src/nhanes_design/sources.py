"""Where the data comes from. No third-party imports, so the download script runs on plain Python."""
from pathlib import Path

FILES = ["DEMO_J", "BPX_J", "BPQ_J", "DIQ_J", "GHB_J"]
URL = "https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2017/DataFiles/{name}.xpt"
RAW = Path(__file__).resolve().parents[2] / "data" / "raw"
