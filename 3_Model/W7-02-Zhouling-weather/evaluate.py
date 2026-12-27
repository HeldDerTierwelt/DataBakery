"""Re-score saved predictions without consuming training starts."""
import numpy as np
import pandas as pd
from weather_data import HERE, ROOT, prep, benchmarks, MODES
from bakery_baseline import segments

OUT = HERE / "results"
SEED_COLS = ["seed42", "seed123", "seed2026"]


def score(variant, ref, seg):
    rows = pd.read_csv(OUT/variant/"validation.csv", parse_dates=["Datum"])
    pd.testing.assert_frame_equal(rows[ref.columns], ref)
    assert np.isfinite(rows[SEED_COLS]).all().all() and (rows.Umsatz > 0).all()
    results = []
    for name in seg:
        for value, ids in seg.groupby(name, observed=True, sort=True).groups.items():
            part = rows.loc[ids]
            err = part[["baseline", "pred"] + SEED_COLS].sub(part.Umsatz, axis=0).abs()
            item = dict(segment=name, value=str(value), n=len(part))
            for metric, scores in [("mape", 100*err.div(part.Umsatz, axis=0).mean()),
                                   ("mae", err.mean())]:
                runs = scores[SEED_COLS]
                for label, score in scores.items():
                    key = {"baseline":"card1", "pred":"card7"}.get(label, label)
                    item[f"{key}_{metric}"] = score
                item[f"mean_{metric}"] = runs.mean()
                item[f"range_{metric}"] = runs.max()-runs.min()
            results.append(item)
    table = pd.DataFrame(results)
    old = pd.read_csv(ROOT/"3_Model/output/card_07/kiel_week_metrics.csv")
    pd.testing.assert_frame_equal(table[old.columns.intersection(table.columns)],
                                  old[old.columns.intersection(table.columns)])
    table.insert(0, "variant", variant)
    table.to_csv(OUT/variant/"metrics.csv", index=False)
    return table


def evaluate():
    ref = benchmarks(prep.split(prep.load_sales())[1])
    seg = segments(ref)
    tables = [score(mode, ref, seg) for mode in MODES]
    base = tables[0]
    for table in tables:
        table["gain_pp"] = base.mean_mape - table.mean_mape
    result = pd.concat(tables, ignore_index=True)
    result.to_csv(OUT/"comparison.csv", index=False)
    return result


if __name__ == "__main__":
    print(evaluate().query("segment in ['overall','group']").round(3).to_string(index=False))
