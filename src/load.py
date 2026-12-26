"""Clean the raw files and load them into a SQLite database. Run: python -m src.load"""

import io
import sqlite3
import tarfile
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
DB = ROOT / "data" / "food_shock.db"


def read_prices(archive):
    """Read every daily English CSV without unpacking the archive.

    The source stores each day twice, in English and in Nepali. Only the Nepali copies
    have non-ASCII names, so skipping those avoids counting every price twice.
    """
    days = []
    with tarfile.open(archive) as tar:
        for member in tar:
            if member.name.endswith(".csv") and member.name.isascii():
                days.append(pd.read_csv(io.BytesIO(tar.extractfile(member).read())))
    return pd.concat(days, ignore_index=True)


def clean_prices(raw):
    prices = raw.set_axis(["date", "product", "unit", "max_price", "min_price", "price"], axis=1)
    prices = prices.assign(
        date=pd.to_datetime(prices["date"]).dt.strftime("%Y-%m-%d"),
        product=prices["product"].str.strip(),
        unit=prices["unit"].str.strip().str.upper(),
    )
    valid = (prices["price"] > 0) & (prices["min_price"] <= prices["max_price"])
    return prices[valid & (prices["unit"] == "KG")].drop_duplicates(["date", "product"])


def clean_incidents(raw):
    keep = raw["hazard"].isin(["Landslide", "Flood"])
    columns = ["incident_id", "incident_date", "hazard", "district_name"]
    return raw.loc[keep, columns].rename(
        columns={"incident_date": "date", "district_name": "district"}
    )


def build(connection, prices, incidents, vegetables, routes):
    tables = {
        "prices": prices.merge(vegetables[["product"]], on="product"),
        "incidents": incidents,
        "vegetables": vegetables,
        "route_districts": routes,
    }
    for name, frame in tables.items():
        frame.to_sql(name, connection, index=False, if_exists="replace")
    connection.execute("CREATE UNIQUE INDEX one_price_per_day ON prices (product, date)")
    connection.execute("CREATE INDEX price_dates ON prices (date, product, price)")
    connection.execute("CREATE INDEX incident_dates ON incidents (date)")
    connection.commit()


def main():
    raw = read_prices(RAW / "kalimati_prices.tar.gz")
    prices = clean_prices(raw)
    incidents = clean_incidents(pd.read_csv(RAW / "hazard_incidents.csv"))
    vegetables = pd.read_csv(ROOT / "data" / "vegetables.csv")
    routes = pd.read_csv(ROOT / "data" / "route_districts.csv")
    DB.unlink(missing_ok=True)
    connection = sqlite3.connect(DB)
    build(connection, prices, incidents, vegetables, routes)
    for table in ("prices", "incidents", "vegetables", "route_districts"):
        count = connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        print(f"{table}: {count:,} rows")
    print(f"raw price rows read: {len(raw):,}")
    print("prices cover", *connection.execute("SELECT MIN(date), MAX(date) FROM prices").fetchone())
    connection.close()


if __name__ == "__main__":
    main()
