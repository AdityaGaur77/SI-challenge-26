"""Why does the score miss storm days? Rank every hold-out event with its signal."""
import pandas as pd
from config import FILES, TEST_YEARS, EVENT_THRESHOLD as TH
from model import add_features, daily_totals, fold, weather_df

pd.set_option("display.width", 220)
g = add_features(daily_totals(FILES).join(weather_df(), how="inner"))
for ty in TEST_YEARS:
    df, _ = fold(ty, g)
    score = df["predicted"]                          # impact ranker (locked design)
    ev = df[df["actual"] >= TH]
    sig = g.loc[ev.index]
    tab = pd.DataFrame({
        "rank": score.rank(ascending=False, method="min").loc[ev.index].astype(int),
        "actual": ev["actual"].astype(int),
        "predicted": ev["predicted"].round(0).astype(int),
        "prob%": (100 * ev["probability"]).round(1),
        "prev_peak": ev["persistence"].astype(int),
        "gust": sig["gust_next"].round(0),
        "precip3": sig["precip3_next"].round(1),
        "dry_d": sig["dry_streak_next"].astype(int),
    }).sort_values("rank")
    cold = (ev["persistence"] < TH).sum()
    print(f"--- {ty}: {len(ev)} events · {cold} cold-start (prev day < {TH:,}) ---")
    print(tab.to_string(), "\n")
