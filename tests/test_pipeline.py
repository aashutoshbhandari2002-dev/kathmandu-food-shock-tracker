import sqlite3

import pandas as pd
import pytest

from src.analyse import luck_test, run_steps
from src.load import build, clean_incidents, clean_prices

VEGETABLES = pd.DataFrame(
    {"product": ["Tomato", "Potato"], "label": ["Tomato", "Potato"], "keeps": ["days", "weeks"]}
)
ROUTES = pd.DataFrame({"district": ["DHADING"], "main_route": ["Prithvi Highway"]})


def incidents(rows):
    frame = pd.DataFrame(rows, columns=["date", "district"])
    return frame.assign(incident_id=range(len(frame)), hazard="Landslide")


def database(price_of, incident_rows):
    dates = pd.date_range("2024-01-01", "2024-12-31").strftime("%Y-%m-%d")
    prices = pd.DataFrame(
        [(d, p, price_of(d, p)) for d in dates for p in VEGETABLES["product"]],
        columns=["date", "product", "price"],
    )
    connection = sqlite3.connect(":memory:")
    build(connection, prices, incidents(incident_rows), VEGETABLES, ROUTES)
    run_steps(connection)
    return connection


def tomato_doubles(date, product):
    return 100 if product == "Tomato" and "2024-07-10" < date <= "2024-07-17" else 50


@pytest.fixture
def connection():
    return database(tomato_doubles, [("2024-07-10", "DHADING")] * 5)


def test_clean_prices_fixes_units_and_drops_bad_rows():
    columns = ["Date", "Product", "Unit", "Max Price", "Min Price", "Avg Price"]
    raw = pd.DataFrame(
        [
            ["2024-01-01", "Tomato ", "Kg", 60, 40, 50],
            ["2024-01-01", "Tomato", "KG", 60, 40, 50],
            ["2024-01-02", "Tomato", "KG", 40, 60, 50],
            ["2024-01-03", "Tomato", "KG", 0, 0, 0],
            ["2024-01-01", "Banana", "Per Dozen", 120, 100, 110],
        ],
        columns=columns,
    )
    cleaned = clean_prices(raw)
    assert cleaned[["date", "product", "unit"]].values.tolist() == [["2024-01-01", "Tomato", "KG"]]


def test_clean_incidents_keeps_only_landslides_and_floods():
    raw = pd.DataFrame(
        {
            "incident_id": [1, 2, 3],
            "incident_date": ["2024-01-01"] * 3,
            "hazard": ["Landslide", "Flood", "Avalanche"],
            "district_name": ["DHADING"] * 3,
        }
    )
    assert clean_incidents(raw)["hazard"].tolist() == ["Landslide", "Flood"]


def test_nearby_bad_days_are_one_shock():
    rows = [(d, "DHADING") for d in ("2024-07-01", "2024-07-15", "2024-07-16") for _ in range(5)]
    connection = database(lambda d, p: 50, rows)
    shocks = connection.execute("SELECT shock_date FROM shocks").fetchall()
    assert shocks == [("2024-07-01",), ("2024-07-16",)]


def test_districts_off_the_supply_roads_do_not_count():
    connection = database(lambda d, p: 50, [("2024-07-01", "ILAM")] * 9)
    assert connection.execute("SELECT COUNT(*) FROM shocks WHERE shock_date IS NOT NULL").fetchone() == (0,)


def test_price_change_compares_the_right_days(connection):
    change = dict(connection.execute("SELECT product, change_pct FROM shock_effects"))
    assert change == {"Tomato": pytest.approx(100), "Potato": pytest.approx(0)}


def test_calm_days_are_far_from_bad_days(connection):
    query = "SELECT COUNT(*) FROM calm_days WHERE date BETWEEN '2024-06-26' AND '2024-07-24'"
    assert connection.execute(query).fetchone() == (0,)


def test_usual_seasonal_change_is_removed():
    # The price grows 1% every day, shock or not, so nothing extra should be left.
    start = pd.Timestamp("2024-01-01")
    connection = database(
        lambda d, p: 50 * 1.01 ** (pd.Timestamp(d) - start).days, [("2024-07-10", "DHADING")] * 5
    )
    change, extra = connection.execute("SELECT change_pct, extra_pct FROM shock_effects").fetchone()
    assert change > 5
    assert extra == pytest.approx(0, abs=0.01)


def test_luck_test_sees_a_real_jump_but_not_a_flat_price(connection):
    assert luck_test(connection, "days", rounds=500)["p_value"] < 0.01
    assert luck_test(connection, "weeks", rounds=500)["p_value"] > 0.5
