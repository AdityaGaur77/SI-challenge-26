"""Ranker bake-off: evaluate alternative score formulations on the locked hold-out folds."""
import pandas as pd
from config import FILES, TEST_YEARS, EVENT_THRESHOLD as TH
from model import add_features, daily_totals, fold, weather_df, catch_rate

pd.set_option("display.width", 240)
g = add_features(daily_totals(FILES).join(weather_df(), how="inner"))
panels = [fold(ty, g)[0] for ty in TEST_YEARS]


def r(s):                                    # descending rank: 1 = highest risk
    return s.rank(ascending=False, method="average")


RANKERS = {
    "prob1.0": lambda d: 1.0 * d["probability"] + (d["predicted"] / TH).clip(upper=1.0),
    "prob1+mag0.5": lambda d: d["probability"] + 0.5 * (d["predicted"] / TH).clip(upper=1.0),
    "half/half": lambda d: 0.5 * d["probability"] / max(1e-9, d["probability"].quantile(.999)) + 0.5 * (d["predicted"] / TH).clip(upper=1.0),
    "half/half_raw": lambda d: 0.5 * d["probability"] + 0.5 * (d["predicted"] / TH).clip(upper=1.0),
    "prob0.5+mag1": lambda d: 0.5 * d["probability"] + (d["predicted"] / TH).clip(upper=1.0),
    "prob10x+magclip": lambda d: 10 * d["probability"] + (d["predicted"] / TH).clip(upper=1.0),
    "mag_only": lambda d: d["predicted"],
}
rows = []
for name, fn in RANKERS.items():
    scores = pd.concat([fn(p) for p in panels])
    acts = pd.concat([p["actual"] for p in panels])
    pooled = (round(catch_rate(acts, scores, 10)[2], 2), round(catch_rate(acts, scores, 30)[2], 2))
    per = tuple(round(catch_rate(p["actual"], fn(p), cut)[2], 2) for p in panels for cut in (10, 30))
    rows.append(dict(ranker=name, catch10=pooled[0], catch30=pooled[1],
                     y2024_10_30=per[:2], y2025_10_30=per[2:]))
print(pd.DataFrame(rows).set_index("ranker").to_string())
