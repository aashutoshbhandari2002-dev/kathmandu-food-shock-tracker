"""Run the SQL files, export the results and test them. Run: python -m src.analyse"""

import json
import sqlite3

import numpy as np
import pandas as pd

from src.load import DB, ROOT

SQL = ROOT / "sql"
OUT = ROOT / "data" / "processed"
STEPS = ["01_shocks", "02_price_changes", "03_shock_effects"]
REPORTS = [
    "04_vegetable_ranking",
    "05_shelf_life",
    "06_shock_list",
    "07_timeline",
    "08_shock_changes",
]
MIN_INCIDENTS = 5


def run_steps(connection, min_incidents=MIN_INCIDENTS, steps=STEPS):
    connection.execute("DROP TABLE IF EXISTS settings")
    connection.execute("CREATE TABLE settings AS SELECT ? AS min_incidents", (min_incidents,))
    for step in steps:
        connection.executescript((SQL / f"{step}.sql").read_text(encoding="utf-8"))


def luck_test(connection, keeps=None, rounds=10_000, seed=1):
    """How often would randomly chosen calm days look as extreme as the real shocks?

    Each round swaps every shock for one random calm day from the same season, then
    averages the results. The p-value is the share of rounds at least as high as reality.
    """
    where = "" if keeps is None else f"WHERE v.keeps = '{keeps}'"
    daily = pd.read_sql(
        f"""SELECT c.date, AVG(c.change_pct) AS change FROM price_changes c
            JOIN vegetables v ON v.product = c.product {where} GROUP BY c.date""",
        connection,
    ).set_index("date")["change"]
    matches = pd.read_sql("SELECT * FROM season_matches", connection)
    pools = {
        shock: daily.reindex(group["calm_date"]).dropna().to_numpy()
        for shock, group in matches.groupby("shock_date")
        if shock in daily.index
    }
    actual = daily.reindex(list(pools)).mean()
    rng = np.random.default_rng(seed)
    random = np.mean([rng.choice(pool, rounds) for pool in pools.values()], axis=0)
    return {
        "shocks": len(pools),
        "change_after_shocks_pct": round(float(actual), 1),
        "usual_change_pct": round(float(random.mean()), 1),
        "p_value": round(float((np.sum(random >= actual) + 1) / (rounds + 1)), 4),
    }


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB)
    checks = {}
    # The cut-off of 5 incidents is a choice, so the test is repeated with 4 and 6.
    # The price changes do not depend on the cut-off and are only built once.
    run_steps(connection, steps=["02_price_changes"])
    for cutoff in (4, 6, MIN_INCIDENTS):
        run_steps(connection, cutoff, steps=["01_shocks", "03_shock_effects"])
        checks[f"all vegetables, {cutoff}+ incidents"] = luck_test(connection)
    for keeps in ("days", "in between", "weeks"):
        checks[f"keeps for {keeps}"] = luck_test(connection, keeps)
    (OUT / "luck_test.json").write_text(json.dumps(checks, indent=2) + "\n", encoding="utf-8")
    print(pd.DataFrame(checks).T.to_string())
    for report in REPORTS:
        table = pd.read_sql((SQL / f"{report}.sql").read_text(encoding="utf-8"), connection)
        table.to_csv(OUT / f"{report[3:]}.csv", index=False)
        print(f"\n{report}: {len(table)} rows\n{table.head(10).to_string(index=False)}")
    connection.close()


if __name__ == "__main__":
    main()
