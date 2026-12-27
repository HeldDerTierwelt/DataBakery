"""Re-score saved predictions without consuming training starts."""
import numpy as np
import pandas as pd
from w7_data import HERE, ROOT, prep, benchmarks, KEY
from bakery_baseline import segments

OUT = HERE / "results"
SEED_COLS = ["seed42", "seed123", "seed2026"]


def evaluate():
    val = prep.split(prep.load_sales())[1]
    ref = benchmarks(val)
    rows = pd.read_csv(OUT/"validation.csv", parse_dates=["Datum"])
    pd.testing.assert_frame_equal(rows[ref.columns], ref)
    assert np.isfinite(rows[SEED_COLS]).all().all() and (rows.Umsatz > 0).all()
    seg = segments(rows)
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
    table.to_csv(OUT/"metrics.csv", index=False)
    all_rows = table.iloc[0]
    key = table.query("segment == 'group' and value in ['1','2','5']")
    assert len(key) == 3
    gain = all_rows.card7_mape - all_rows.mean_mape
    adopt = gain >= 0.5 and gain > all_rows.range_mape and (
        key.mean_mape - key.card7_mape <= 1).all()
    manager = all_rows.mean_mape <= 0.9*all_rows.card1_mape and (
        key.mean_mape < key.card1_mape).all()
    print("Adopt:", adopt, "Manager threshold:", manager)
    return table


if __name__ == "__main__":
    print(evaluate().iloc[:7].round(3).to_string(index=False))
