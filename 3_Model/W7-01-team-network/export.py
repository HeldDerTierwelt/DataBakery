"""Local export only. Choose a method explicitly; never train or upload."""
import argparse
from w7_data import export_mean
import sys
import numpy as np
import pandas as pd
from train import OUT, ROOT, prep, network, SEEDS, features, submission
import json

sys.path.insert(0, str(ROOT / "checks"))
from invariants import check_submission


def export(method):
    test = pd.read_csv(ROOT/"data/kaggle/test.csv", parse_dates=["Datum"])
    x = features(test, prep.load_kiwo().Datum)
    forecasts = []
    for seed in SEEDS if method == "mean" else (42,):
        meta = json.loads((OUT/f"seed{seed}.json").read_text())
        assert list(x) == meta["inputs"]
        model = network(x.shape[1], seed)
        model.load_weights(OUT/f"seed{seed}.weights.h5")
        z = model(x.to_numpy(), training=False).numpy().ravel().astype(float)
        forecasts.append(z*meta["std"] + meta["mean"])
    average = np.mean(forecasts, axis=0)
    if method == "mean":
        audit = pd.DataFrame({"id": test.id, **{
            f"seed{seed}": values for seed, values in zip(SEEDS, forecasts)
        }, "raw_mean": average, "needs_review": average <= 0})
        audit.to_csv(OUT/"forecast_audit.csv", index=False)
    result = export_mean(test.id, average) if method == "mean" else submission(test.id, average)
    path = OUT/f"submission_{method}.csv"
    result.to_csv(path, index=False)
    check_submission(path, test)
    print("K17 passed:", len(result), "rows", path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("method", choices=["mean", "seed42"])
    export(parser.parse_args().method)
