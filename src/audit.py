"""Inside-the-model audit: training positives, fitted sharpness, head of the ranking."""
import numpy as np
import pandas as pd
from config import FILES, EVENT_THRESHOLD as TH
from model import FEATS, WFEATS, add_features, daily_totals, fold, weather_df

pd.set_option("display.width", 220)
g = add_features(daily_totals(FILES).join(weather_df(), how="inner"))
hist = g[g.index.year < 2024]
h = hist[hist["target"].notna()]
y = (h["target"] >= TH).astype(int)
print("train positives:", int(y.sum()), "/", len(h))
cols = ["gust_next", "precip3_next", "dry_streak_next", "peak_lag0"]
print("\npositives vs negatives (mean of key signals):")
print(pd.DataFrame({"event": h.loc[y == 1, cols].mean(), "quiet": h.loc[y == 0, cols].mean()}).round(1))
print("\ntop-8 training days by gust_next (did they produce events?):")
sel = h.nlargest(8, "gust_next")
print(sel[["gust_next", "precip3_next", "peak_lag0", "target"]].assign(ev=y.loc[sel.index]).round(1))

df, m = fold(2024, g)
ptr = pd.Series(m["clf"].predict_proba(h[FEATS])[:, 1], index=h.index)
pw = pd.Series(m["clfw"].predict_proba(h[WFEATS])[:, 1], index=h.index)
print("\nfitted-model CHECK on its OWN training data:",
      "max prob full =", round(float(ptr.max()), 3),
      "| max prob weather-only =", round(float(pw.max()), 3),
      "| days any clf > 0.5:", int((ptr > .5).sum()) + int((pw > .5).sum()))

probs = df["probability"]
print("2024 test prob percentiles:", [round(float(np.quantile(probs, q)), 4) for q in (.5, .9, .99, .995, .999, 1)])
head = probs.nlargest(12)
show = df.loc[head.index, ["actual", "predicted", "probability"]].assign(
    gust=g.loc[head.index, "gust_next"].round(0), prec3=g.loc[head.index, "precip3_next"].round(1))
print("\ntop-12 test days by probability:")
print(show.round(3))
