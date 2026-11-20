"""Sanity-peek at the weather file around the mysterious calm-weather giant events."""
import pandas as pd

w = pd.read_csv("data/processed/weather.csv", parse_dates=["time"]).set_index("time")
cols = ["wind_speed_10m_max", "wind_gusts_10m_max", "precipitation_sum", "temperature_2m_max"]
for lo, hi, tag in (("2023-02-16", "2023-02-21", "Feb 2023 (55k/50k calm event)"),
                    ("2022-09-04", "2022-09-17", "Sep 2022 (heat wave / EPSS)"),
                    ("2025-02-02", "2025-02-06", "Feb 2025 storm that 'should' have been huge")):
    print(f"--- {tag} ---")
    print(w.loc[lo:hi, cols].round(1))
