"""Shared helpers for the UrbanShelf demand forecasting project."""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import seaborn as sns

PALETTE = ["#1B4965", "#5FA8D3", "#CAE9FF", "#F4A259", "#BC4B51", "#8CB369", "#62B6CB", "#5B8E7D"]


def set_style():
    """Consistent chart style for every notebook."""
    sns.set_theme(style="whitegrid", palette=PALETTE, font_scale=1.0)
    plt.rcParams.update({
        "figure.figsize": (12, 5), "figure.dpi": 110, "axes.titleweight": "bold", "axes.titlesize": 13,
        "axes.spines.top": False, "axes.spines.right": False, "savefig.bbox": "tight",
    })


def inr(x, pos=None):
    """Format a number as Indian-style rupees: lakh (L) and crore (Cr)."""
    if abs(x) >= 1e7:
        return f"₹{x / 1e7:.1f} Cr"
    if abs(x) >= 1e5:
        return f"₹{x / 1e5:.1f} L"
    if abs(x) >= 1e3:
        return f"₹{x / 1e3:.0f}K"
    return f"₹{x:.0f}"


inr_axis = mtick.FuncFormatter(inr)


def memory_mb(df: pd.DataFrame) -> float:
    return round(df.memory_usage(deep=True).sum() / 1024 ** 2, 1)


# ------------------------------------------------------------ forecast accuracy metrics
def wape(actual, forecast):
    """Weighted absolute percentage error: robust when many days have zero sales."""
    actual, forecast = np.asarray(actual, float), np.asarray(forecast, float)
    return np.abs(actual - forecast).sum() / np.abs(actual).sum()


def bias(actual, forecast):
    """Positive = over-forecasting (excess stock), negative = under-forecasting (stockouts)."""
    actual, forecast = np.asarray(actual, float), np.asarray(forecast, float)
    return (forecast - actual).sum() / actual.sum()


def evaluate(actual, forecast, name="model"):
    actual, forecast = np.asarray(actual, float), np.asarray(forecast, float)
    return pd.Series({
        "MAE": np.mean(np.abs(actual - forecast)),
        "RMSE": np.sqrt(np.mean((actual - forecast) ** 2)),
        "WAPE %": 100 * wape(actual, forecast),
        "Bias %": 100 * bias(actual, forecast),
    }, name=name)
