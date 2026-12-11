"""Rebuild the offline six-day actual/backtest/submission charts (Python 3, pandas, NumPy)."""
import base64
import json
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = Path(__file__).with_name("overview.html")
HORIZON = 289


def encode(matrix):
    a = np.ascontiguousarray(matrix, dtype="<f8")
    if a.ndim != 2 or a.shape[1] != 273 or not np.isfinite(a).all() or a.min() < 0:
        raise ValueError(f"Invalid flow matrix: {a.shape}")
    return base64.b64encode(a.tobytes()).decode("ascii")


def build(name, train, library):
    future = pd.read_csv(ROOT / f"submissions/submission_grid_273_{name}.csv", index_col="timestamp")
    assert train.columns.equals(future.columns) and future.shape == (HORIZON, 273)
    times = train.index.append(future.index)
    assert pd.to_datetime(times).to_series().diff().dropna().eq(pd.Timedelta(minutes=5)).all()
    series = [{"name": "历史实测", "start": 0, "matrix": encode(train)}]
    starts = [861, 1006, 1150, 1295, 1439] if name == "multiscale" else [861, 1150, 1439]
    for n in starts:
        if name == "multiscale":
            values = np.load(ROOT / f"points/multiscale/pred_{n}.npy", allow_pickle=False)
        else:
            df = pd.read_csv(ROOT / f"points/v2/grid273_v2_fold_{n}.csv", index_col="timestamp")
            assert df.index.equals(train.index[n:n+HORIZON]) and df.columns.equals(train.columns)
            values = df.to_numpy()
        assert values.shape == (HORIZON, 273)
        series.append({"name": f"回测 · 起点 {n}", "start": n, "matrix": encode(values)})
    series.append({"name": "正式提交", "start": len(train), "matrix": encode(future)})
    payload = {"times": list(times), "grids": list(train.columns), "series": series}
    html = TEMPLATE.read_text(encoding="utf-8")
    html = html.replace("__TITLE__", "Multiscale" if name == "multiscale" else "V2")
    html = html.replace("__PAYLOAD__", json.dumps(payload, separators=(",", ":")))
    (ROOT / f"charts/{name}/all-points.html").write_text(html.replace("__PLOTLY__", library), encoding="utf-8")


if __name__ == "__main__":
    with zipfile.ZipFile(ROOT / "models/Grid273_multiscale_model.zip") as z:
        with z.open("Grid273_multiscale/base/competition-data/grid_273/grid_train.csv") as f:
            train = pd.read_csv(f, index_col="timestamp")
    assert train.shape == (1728, 273)
    archived = (ROOT / "charts/multiscale/forecast.html").read_text(encoding="utf-8")
    library = archived.split("<script>", 1)[1].split("</script>", 1)[0]
    assert "plotly" in library[:1000].lower()
    for name in ("multiscale", "v2"):
        build(name, train, library)
