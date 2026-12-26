"""Download the two public datasets into data/raw. Run: python -m src.download"""

import urllib.request
from pathlib import Path

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
SOURCES = {
    "kalimati_prices.tar.gz": "https://codeload.github.com/ErKiran/kalimati/tar.gz/refs/heads/master",
    "hazard_incidents.csv": (
        "https://raw.githubusercontent.com/malikbello/nepal-district-hazard-dataset"
        "/main/data/hazard_incidents.csv"
    ),
}


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    for name, url in SOURCES.items():
        target = RAW / name
        if target.exists():
            print(f"{name}: already downloaded")
            continue
        print(f"{name}: downloading...")
        partial = target.with_suffix(".part")
        urllib.request.urlretrieve(url, partial)
        partial.replace(target)  # a broken download never looks finished


if __name__ == "__main__":
    main()
