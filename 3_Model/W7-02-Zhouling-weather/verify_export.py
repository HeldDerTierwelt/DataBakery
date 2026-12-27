"""Replay all nine models and export weather forecasts locally, without refitting."""
import sys
import json
import numpy as np
import pandas as pd
from train import OUT, ROOT, prep, network, SEEDS, prepare, attach_weather, MODES
from weather_data import features, submission
sys.path.insert(0, str(ROOT/"checks"))
from invariants import check_submission


def main():
    sales, dates, weather = prep.load_sales(), prep.load_kiwo().Datum, prep.load_weather()
    joined, means = attach_weather(sales, weather)
    test = pd.read_csv(ROOT/"data/kaggle/test.csv", parse_dates=["Datum"])
    future, _ = attach_weather(test, weather, means)
    for col in prep.WEATHER_REQUIRED:
        missing = ~future.Datum.isin(weather.dropna(subset=[col]).Datum)
        np.testing.assert_allclose(future.loc[missing, col],
                                   future.loc[missing, "Datum"].dt.month.map(means[col]))
    print("Future dates with weather gaps:", future.loc[future.Wetter_fehlt==1,"Datum"].nunique())
    for mode in MODES:
        folder = OUT/mode
        d = prepare(joined, dates, mode)
        saved = pd.read_csv(folder/"validation.csv")
        x = features(future, dates, mode)
        forecasts = []
        for seed in SEEDS:
            name = f"seed{seed}"
            meta = json.loads((folder/f"{name}.json").read_text())
            assert list(x) == meta["inputs"] == list(d.xv)
            model = network(x.shape[1], seed)
            model.load_weights(folder/f"{name}.weights.h5")
            z = model(d.xv.to_numpy(), training=False).numpy().ravel()
            np.testing.assert_allclose(d.euros(z), saved[name], atol=1e-4)
            loss = pd.read_csv(folder/f"{name}.csv").val_loss.min()
            np.testing.assert_allclose(np.mean((z-d.yv)**2), loss, rtol=1e-5)
            if mode != "reference":
                forecasts.append(d.euros(model(x.to_numpy(), training=False).numpy()))
        print(mode, "all three validation forecasts and losses reproduced")
        if forecasts:
            avg = np.mean(forecasts, axis=0)
            bad = avg <= 0
            print("Nonpositive means:", test.id[bad].tolist(), avg[bad])
            if bad.any():
                if not test.id[bad].eq(1812246).all():
                    print("Not exporting: no agreed fallback for these IDs")
                    continue
                base = pd.read_csv(ROOT/"2_BaselineModel/output/baseline_submission.csv", index_col="id")
                avg[bad] = base.at[1812246, "umsatz"]
            path = folder/"submission_mean.csv"
            submission(test.id, avg).to_csv(path, index=False)
            check_submission(path, test)
            print("K17 passed", path.name, len(test))


if __name__ == "__main__":
    main()
