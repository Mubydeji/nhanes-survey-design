"""Download the NHANES 2017 to 2018 files into data/raw and write their checksums.

    python scripts/fetch_data.py            download, then write data/raw/CHECKSUMS.sha256 if it is missing
    python scripts/fetch_data.py --verify   check the files on disk against the stored checksums
"""
import hashlib
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from nhanes_design.prepare import FILES, RAW, URL  # noqa: E402

SUMS = RAW / "CHECKSUMS.sha256"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def verify():
    stored = dict(line.split("  ")[::-1] for line in SUMS.read_text().split("\n") if line)
    bad = [n for n, h in stored.items() if not (RAW / n).exists() or sha(RAW / n) != h]
    if bad:
        raise SystemExit(f"checksum mismatch or missing: {bad}")
    print(f"{len(stored)} files match their stored checksums")


def main():
    if "--verify" in sys.argv:
        return verify()
    RAW.mkdir(parents=True, exist_ok=True)
    for name in FILES:
        target = RAW / f"{name}.xpt"
        with urllib.request.urlopen(URL.format(name=name), timeout=120) as r:  # noqa: S310 (fixed https CDC URL)
            target.write_bytes(r.read())
        print("downloaded", target.name, target.stat().st_size, "bytes")
    if not SUMS.exists():
        SUMS.write_text("".join(f"{sha(RAW / f'{n}.xpt')}  {n}.xpt\n" for n in FILES), encoding="utf-8")
        print("wrote", SUMS.name)
    verify()


if __name__ == "__main__":
    main()
