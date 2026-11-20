"""Part B4: simpler and steadier model families on the SAME development panel.

  python src/b4_variants.py

Protocol is locked in DECISIONS.md (2026-11-13, Part B4) before this runs. V1/V2/V3 below
are the whole variant set; the keep/drop rule is fixed in advance (2024 decides; 2025 is
reported after, labeled already-known, never used to choose). The frozen model is untouched;
model FAMILIES only — no features, no re-tuning of the frozen design.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor

import fairtest as ft
from config import REPORT

DEV_YEAR, FINAL_YEAR, BUDGETS = ft.DEV_YEAR, ft.FINAL_YEAR, ft.BUDGETS
TH = ft.TH
COUNTIES = ft.COUNTIES
METHODS = ("model", "logistic", "v1_logistic_c0.01", "v1_logistic_c0.1",
           "v2_monotone_hgb", "v3_blend")
PAIRS = ("v1_logistic_c0.01", "v1_logistic_c0.1", "v2_monotone_hgb", "v3_blend")


def main():
    REPORT.mkdir(parents=True, exist_ok=True)
    panels, _ = ft.build_panels()           # prints its own progress; cached data only

    scores = {}
    v2_errors = []
    for tag in COUNTIES:
        for ty in (DEV_YEAR, FINAL_YEAR):
            p = panels[(tag, ty)]
            df, te, h, usable = p["df"], p["te"], p["h"], p["usable"]
            n = len(df)
            lr3 = df["logistic"]
            S = {
                "model": df["predicted"].astype(float),
                "logistic": lr3.astype(float),
                "v1_logistic_c0.01": ft.logistic_scores(h, usable, te, C=1e-2),
                "v1_logistic_c0.1": ft.logistic_scores(h, usable, te, C=1e-1),
                # V3: rank-average of the frozen model rank and the A3 logistic rank
                "v3_blend": (0.5 * (n - df["predicted"].rank(ascending=False) + 1)
                             + 0.5 * (n - lr3.rank(ascending=False) + 1)) / n,
            }
            try:
                mc = [1 if f in ("wind_next", "gust_next", "wet_wind_next") else 0 for f in usable]
                y = (h["target"].values >= TH).astype(int)
                reg = HistGradientBoostingRegressor(
                    max_iter=600, learning_rate=0.05, max_leaf_nodes=7,
                    min_samples_leaf=30, random_state=0, early_stopping=False,
                    monotone_constraints=mc)
                reg.fit(h[usable], np.log1p(np.clip(h["target"].values, 0, None)),
                        sample_weight=np.where(y == 1, 5, 1.0))
                S["v2_monotone_hgb"] = pd.Series(np.expm1(reg.predict(te[usable])), index=te.index)
            except Exception as e:            # logged, never substituted with a look-alike
                v2_errors.append(f"{tag}/{ty}: {type(e).__name__}: {e}")
                S["v2_monotone_hgb"] = None
            scores[(tag, ty)] = S

    out = dict(experiment="B4 simpler/steadier model families",
               protocol="DECISIONS 2026-11-13 Part B4 (locked before run; 2024 decides, "
                        "2025 reported after, labeled already-known, never used to choose)",
               counties=list(COUNTIES), budgets=list(BUDGETS), threshold=TH,
               weather="real as-issued previous_day1 forecasts; observed-weather training rows",
               pooled={str(DEV_YEAR): {m: {} for m in METHODS},
                       str(FINAL_YEAR): {m: {} for m in METHODS}},
               paired_2024_k30={}, v2_errors=v2_errors)

    for ty in (DEV_YEAR, FINAL_YEAR):
        for k in BUDGETS:
            acc = {m: dict(events=0, caught=0, flags=0) for m in METHODS}
            for tag in COUNTIES:
                df = panels[(tag, ty)]["df"]
                ev_idx = df.index[df["actual"] >= TH]
                events = len(ev_idx)
                for m in METHODS:
                    s = scores[(tag, ty)][m]
                    if s is None:
                        continue
                    flagged = ft.top_k(s, k)
                    acc[m]["events"] += events
                    acc[m]["caught"] += int(sum(d in flagged for d in ev_idx))
                    acc[m]["flags"] += len(flagged)
            for m in METHODS:
                if acc[m]["events"] == 0:
                    continue
                out["pooled"][str(ty)][m][k] = dict(
                    events=acc[m]["events"], caught=acc[m]["caught"],
                    catch=round(acc[m]["caught"] / acc[m]["events"], 4),
                    flags_per_county_year=round(acc[m]["flags"] / len(COUNTIES), 2))

    # paired tests at k=30, development year only; mcnemar(variant, base) always
    for base in ("model", "logistic"):
        for m in PAIRS:
            days = []
            for tag in COUNTIES:
                df = panels[(tag, DEV_YEAR)]["df"]
                v = scores[(tag, DEV_YEAR)][m]
                if v is None:
                    continue
                ev_idx = df.index[df["actual"] >= TH]
                b_flag = ft.top_k(scores[(tag, DEV_YEAR)][base], 30)
                v_flag = ft.top_k(v, 30)
                for d in ev_idx:
                    days.append((int(d in v_flag), int(d in b_flag)))
            v = np.array([x[0] for x in days])
            b = np.array([x[1] for x in days])
            out["paired_2024_k30"][f"{m}_vs_{base}"] = dict(
                n=int(len(days)),
                mcnemar=ft.mcnemar(v, b),
                variant_only=int(((v == 1) & (b == 0)).sum()),
                base_only=int(((v == 0) & (b == 1)).sum()))

    (REPORT / "b4_variants.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out["pooled"], indent=1))
    print(json.dumps(out["paired_2024_k30"], indent=1))
    print("v2_errors:", out["v2_errors"])


if __name__ == "__main__":
    main()
