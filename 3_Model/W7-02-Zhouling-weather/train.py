"""Run once per stage. Saved evidence lets the notebook replay without new fits."""
import os
os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"
import hashlib
import json
import subprocess
import sys
import time
from datetime import datetime

import numpy as np
import pandas as pd
import tensorflow as tf
from tensorflow import keras
from weather_data import HERE, ROOT, prep, prepare, benchmarks, attach_weather, MODES

tf.config.experimental.enable_op_determinism()
tf.config.threading.set_intra_op_parallelism_threads(1)
tf.config.threading.set_inter_op_parallelism_threads(1)
SEEDS = (42, 123, 2026)
OUT = HERE / "results"


def network(width, seed):
    keras.backend.clear_session()
    keras.utils.set_random_seed(seed)
    model = keras.Sequential([
        keras.Input((width,)), keras.layers.BatchNormalization(),
        keras.layers.Dense(16, activation="relu"),
        keras.layers.Dense(16, activation="relu"), keras.layers.Dense(1),
    ])
    model.compile(optimizer=keras.optimizers.Adam(0.001), loss="mse")
    return model


def run(stage, variant):
    dest = OUT / variant
    dest.mkdir(parents=True, exist_ok=True)
    sales, dates = prep.load_sales(), prep.load_kiwo().Datum
    weather = prep.load_weather()
    version = hashlib.sha256((sales.to_csv(index=False)+dates.to_csv(index=False)+weather.to_csv(index=False)).encode()).hexdigest()
    joined, means = attach_weather(sales, weather)
    d = prepare(joined, dates, variant)
    assert joined.Wetter_fehlt.sum() == 70 and d.val.Wetter_fehlt.sum() == 64
    assert joined.loc[joined.Wetter_fehlt == 1, "Datum"].nunique() == 12
    ref = benchmarks(d.val)
    x, xv = d.x.to_numpy(), d.xv.to_numpy()
    assert d.x.index.equals(d.train.index) and d.xv.index.equals(d.val.index)
    np.testing.assert_allclose(d.euros(d.y), d.train.Umsatz, atol=0.0001)
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()

    def fit(name, seed, mode):
        record = dest / f"{name}.json"
        if len(list(OUT.glob("*/*.json"))) >= 15 or record.exists():
            raise RuntimeError("Run already started or 15-start budget exhausted")
        model = network(x.shape[1], seed)
        # Inference initially assumes zero mean and unit variance even for Celsius.
        # Measure the actual training-mode loss, restoring BN state before fitting.
        cold = float(np.mean((model(x, training=False).numpy().ravel()-d.y)**2))
        weights = model.get_weights()
        initial = float(np.mean((model(x, training=True).numpy().ravel()-d.y)**2))
        model.set_weights(weights)
        for before, after in zip(weights, model.get_weights()):
            np.testing.assert_array_equal(before, after)
        info = dict(start=datetime.now().isoformat(), commit=commit, data=version,
                    tensorflow=tf.__version__, seed=seed, mode=mode, initial=initial, cold=cold,
                    mean=d.mean, std=d.std, inputs=d.x.columns.tolist())
        print(name, "initial", initial, flush=True)
        assert 0.1 < initial < 5
        record.write_text(json.dumps(info, indent=2))
        start = time.monotonic()
        if mode == "batch":
            idx = np.random.default_rng(seed).choice(len(x), 32, replace=False)
            loss = []
            for _ in range(1500):
                model.reset_metrics()
                loss.append(float(model.train_on_batch(x[idx], d.y[idx])))
                if loss[-1] < 0.0001:
                    break
            history = {"loss": loss}
        else:
            stop = keras.callbacks.EarlyStopping(monitor="val_loss", patience=20,
                                                 restore_best_weights=True)
            history = model.fit(x, d.y, validation_data=(xv, d.yv), batch_size=32,
                                epochs=3 if mode=="debug" else 300, callbacks=[stop],
                                verbose=0).history
        info.update(seconds=time.monotonic()-start, epochs=len(history["loss"]))
        pd.DataFrame(history).to_csv(dest / f"{name}.csv", index=False)
        record.write_text(json.dumps(info, indent=2))
        print(name, info["epochs"], history["loss"][-1], flush=True)
        return model, history

    if stage == "debug":
        _, a = fit("debug1", 42, "debug")
        _, b = fit("debug2", 42, "debug")
        assert a == b
        print("Identical curves", a, x.shape, x.dtype, d.y.shape, d.y.dtype)
        sample = d.train[["Datum","Warengruppe","Umsatz"]].head().copy()
        sample["scaled"] = d.y[:5]
        sample["decoded"] = [", ".join(row.index[row == 1]) for _, row in d.x.head().iterrows()]
        sample[list(MODES[variant])] = d.train[list(MODES[variant])].head()
        sample.to_csv(dest/"batch_preview.csv", index=False)
        print(sample.to_string(index=False), "mean MSE", np.mean(d.y**2),
              "MAPE targets 22.0423 / 18.1929", flush=True)
        _, h = fit("overfit", 42, "batch")
        assert h["loss"][-1] < 0.001
    elif stage == "train":
        debug = OUT / "temperature"
        assert (debug/"debug1.csv").read_bytes() == (debug/"debug2.csv").read_bytes()
        assert pd.read_csv(debug/"overfit.csv").loss.iloc[-1] < 0.001
        assert json.loads((debug/"debug1.json").read_text())["data"] == version
        means.to_csv(dest/"monthly_means.csv")
        for seed in SEEDS:
            name = f"seed{seed}"
            model, h = fit(name, seed, "full")
            pred = d.euros(model(xv, training=False).numpy())
            assert np.isfinite(pred).all()
            ref[name] = pred
            ref.to_csv(dest/"validation.csv", index=False)
            model.save_weights(dest/f"{name}.weights.h5")
            print("best epoch", np.argmin(h["val_loss"])+1,
                  "MAPE", 100*(ref[name]/ref.Umsatz-1).abs().mean(), "min", pred.min(), flush=True)
    else:
        raise ValueError("Choose debug or train")


if __name__ == "__main__":
    if sys.argv[1] == "debug":
        run("debug", "temperature")
    elif sys.argv[1] == "train":
        for variant in sys.argv[2:] or MODES:
            print(variant, flush=True)
            run("train", variant)
    else:
        raise ValueError("Choose debug or train")
