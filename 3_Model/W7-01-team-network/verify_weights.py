"""Reproduce validation forecasts by inference only. No new training."""
from train import OUT, SEEDS, network, prep, prepare
import numpy as np
import pandas as pd


def verify():
    d = prepare(prep.load_sales(), prep.load_kiwo().Datum)
    saved = pd.read_csv(OUT/"validation.csv")
    print("Training Christmas Eves", d.train.loc[d.x.holiday_christmas_eve == 1, "Datum"].unique())
    for seed in SEEDS:
        model = network(d.x.shape[1], seed)
        model.load_weights(OUT/f"seed{seed}.weights.h5")
        z = model(d.xv.to_numpy(), training=False).numpy().ravel()
        pred = d.euros(z)
        np.testing.assert_allclose(pred, saved[f"seed{seed}"], atol=1e-4)
        mse = np.mean((z-d.yv)**2)
        best = pd.read_csv(OUT/f"seed{seed}.csv").val_loss.min()
        np.testing.assert_allclose(mse, best, rtol=1e-5)
        print(seed, "restored loss", mse, "negative rows", (pred < 0).sum())
        print("Zero threshold:", -d.mean/d.std, "outputs below it:", z[pred<0])


if __name__ == "__main__":
    verify()
