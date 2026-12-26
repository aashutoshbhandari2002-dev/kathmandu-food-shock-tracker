"""Put the results into one web page that works offline. Run: python -m src.dashboard"""

import json

import pandas as pd

from src.analyse import OUT
from src.load import ROOT

TABLES = ["vegetable_ranking", "shelf_life", "shock_list", "timeline", "shock_changes"]


def main():
    data = {
        name: json.loads(pd.read_csv(OUT / f"{name}.csv").to_json(orient="records"))
        for name in TABLES
    }
    template = (ROOT / "src" / "dashboard_template.html").read_text(encoding="utf-8")
    page = template.replace("__DATA__", json.dumps(data, separators=(",", ":")))
    target = ROOT / "docs" / "index.html"
    target.write_text(page, encoding="utf-8")
    print(f"written: {target}")


if __name__ == "__main__":
    main()
