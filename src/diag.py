"""Quick distribution diagnostics for the Alameda daily peak series."""
import pandas as pd
from config import FILES
from model import daily_totals

g = daily_totals(FILES)
by_year = g.groupby(g.index.year)["peak"]
print(by_year.agg(["count", "median", "max"]).to_string(), "\n")
cuts = [2_000, 5_000, 10_000, 20_000, 50_000]
tab = {y: {c: int((s >= c).sum()) for c in cuts} for y, s in g["peak"].groupby(g.index.year)}
print(pd.DataFrame(tab).T.to_string(), "\n")
for y in sorted(g.index.year.unique()):
    top = g[g.index.year == y]["peak"].nlargest(3)
    print(y, " | ".join(f"{d.date()}:{v:>7,.0f}" for d, v in top.items()))
print("\nnegatives/zeros:", int((g["peak"] <= 0).sum()), " days total:", len(g))
