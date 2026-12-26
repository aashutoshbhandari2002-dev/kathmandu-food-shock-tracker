# Kathmandu Food Shock Tracker

[![Tests](https://github.com/aashutoshbhandari2002-dev/kathmandu-food-shock-tracker/actions/workflows/tests.yml/badge.svg)](https://github.com/aashutoshbhandari2002-dev/kathmandu-food-shock-tracker/actions/workflows/tests.yml)

Most of Kathmandu's vegetables arrive on a few mountain roads. When landslides and floods hit those roads, which prices rise, and by how much?

This project joins 3 years of daily wholesale prices from Kalimati market with Nepal's landslide and flood records. My guess before starting was that tomatoes would jump the most.

**[Open the live dashboard](https://aashutoshbhandari2002-dev.github.io/kathmandu-food-shock-tracker/)**

![Dashboard with a ranking of vegetables, a price timeline and tomato prices after each shock](docs/images/dashboard.png)

## What I found

- **Shelf life matters most.** After a shock, vegetables that spoil within days cost about 24% more than usual for the season. Ones that keep for weeks, such as potatoes and dry onions, hardly change (about 1%).
- **My tomato guess was only partly right.** Tomatoes rank 5th and 7th of 35, at 39% and 34% above usual. Lettuce, coriander, broad-leaf mustard and green chilli come first.
- **Tomatoes are unpredictable.** The small local tomato rose 169% in July 2024 and 130% in September 2024, but its price fell after five of the 12 shocks.
- **Prices move fast and stay high.** Perishables were about 14% above their earlier level the day after a shock. Two weeks later they were still 39% above it.

| Storage | Vegetables | Change after a shock | Usual change for the season | Extra change |
|---|---|---|---|---|
| Spoils in days | 26 | +20.4% | -3.1% | **+23.6%** |
| In between | 5 | +6.3% | -0.7% | **+7.0%** |
| Keeps for weeks | 6 | +1.4% | +0.8% | **+0.6%** |

Could this be luck? I swapped every shock for a random calm day from the same season, 10,000 times. No round matched the real rise for perishables. The overall result also holds when a shock needs 4 or 6 incidents instead of 5.

## How it works

1. **Clean:** 114,041 price rows are read, checked and reduced to 37 common vegetables sold by the kilogram. The source stores each day in English and in Nepali, so only one copy is used.
2. **Find the shocks:** a shock is a day with at least 5 landslides or floods in 9 districts on the supply roads. Later bad days within two weeks count as the same shock. This gives 15 shocks, and 14 have enough price data.
3. **Compare:** the average price in the 7 days after is compared with the 14 days before.
4. **Remove the season:** the same comparison is made for calm days within 45 days of the same date in any year. The difference is the extra change.

The analysis is in [SQL](sql), run on SQLite. Python loads the data, runs the luck test and builds the dashboard.

## Limits

- The data shows that prices rise after shocks, not that a closed road caused each rise. Heavy rain also damages crops, and there is no complete public record of road closures.
- 14 shocks is a small number, and two very large ones in July and September 2024 pull the averages up.
- Few monsoon days are truly calm, so the usual change for July and August relies on days from the edges of the season.
- Prices are missing for most of September 2025, so the October 2025 floods could not be measured.
- Choosing which vegetables spoil in days or keep for weeks was my own judgement. The list is in [data/vegetables.csv](data/vegetables.csv).

## Run it yourself

You need Python 3.11 or newer.

```bash
pip install -r requirements.txt
python -m src.download
python -m src.load
python -m src.analyse
python -m src.dashboard
python -m pytest
```

Then open `docs/index.html`. The download always fetches the newest data, so later results can differ from the numbers above.

The tables in [data/processed](data/processed) are plain CSV files and can be loaded into Power BI. Start with `shock_changes.csv`, which has one row for each vegetable and shock.

## Data sources

- **Prices:** Kalimati Fruits and Vegetable Market Development Board, collected daily by [ErKiran/kalimati](https://github.com/ErKiran/kalimati). 16 May 2023 to 28 September 2026.
- **Landslides and floods:** [BIPAD Portal](https://bipadportal.gov.np), Government of Nepal, compiled in the [Nepal district hazard dataset](https://github.com/malikbello/nepal-district-hazard-dataset) by Malik Pelumi Bello ([doi:10.5281/zenodo.24729735](https://doi.org/10.5281/zenodo.24729735)).

The raw files are not stored here. The download script gets them from their sources.
