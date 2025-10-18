from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

def write_csv(df: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)

def plot_timeseries(df: pd.DataFrame, out_path: Path) -> None:
    if df.empty:
        return
    fig, ax = plt.subplots()
    ax.plot(df["date"], df["rate"])
    ax.set_xlabel("Date")
    ax.set_ylabel("Rate")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(out_path)
    plt.close(fig)

def plot_rolling(df: pd.DataFrame, out_path: Path) -> None:
    if df.empty or "roll7" not in df.columns:
        return
    fig, ax = plt.subplots()
    ax.plot(df["date"], df["rate"])
    ax.plot(df["date"], df["roll7"])
    ax.set_xlabel("Date")
    ax.set_ylabel("Rate & 7-day Rolling Mean")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(out_path)
    plt.close(fig)
