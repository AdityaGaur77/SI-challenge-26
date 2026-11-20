"""Focus audit on the 2025 fold: what does its model do, and what did it learn from?"""
import numpy as np
import pandas as pd
from config import FILES, EVENT_THRESHOLD as TH
from model import FEATS, WFEATS, add_features, daily_totals, fold, weather_df

pd.set_option("display.width", 230)
g = add_features(daily_totals(FILES).join(weather_df(), how="inner"))
tr = g[(g.index.year >= 2022) & (g.index.year <= 2024)]          # 2025 fold's training era
h = tr[tr["target"].notna()]
ev = h[h["target"] >= TH]
print("2025-fold training window positives:", len(ev), "/", len(h))
print(ev[["gust_next", "precip3_next", "dry_streak_next", "peak_lag0", "target"]].round(1).to_string())

df, m = fold(2025, g)
probs = df["probability"]
print("\nfitted check: training rows any clf prob > 0.5 ->", int((m["clf"].predict_proba(h[FEATS])[:, 1] > .5).sum()),
      "+", int((m["clfw"].predict_proba(h[WFEATS])[:, 1] > .5).sum()))
head = probs.nlargest(15)
print("\ntop-15 test days by probability (2025 fold):")
print(df.loc[head.index, ["actual", "predicted", "probability"]].assign(
    gust=g.loc[head.index, "gust_next"].round(0), prec3=g.loc[head.index, "precip3_next"].round(1),
    pk0=g.loc[head.index, "peak_lag0"].round(0)).round(3))
focus = pd.Timestamp("2025-02-12")
print("\nFeb 12 2025 row in test:", df.loc[focus, ["actual", "predicted", "probability"]].round(3).to_dict())
