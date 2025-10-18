import pandas as pd

def compute_rolling(df: pd.DataFrame, window: int = 7) -> pd.DataFrame:
    """
    Given a DataFrame with columns [date, rate], compute rolling mean.
    """
    if df.empty:
        return df.copy()
    out = df.sort_values("date").reset_index(drop=True).copy()
    out[f"roll{window}"] = out["rate"].rolling(window, min_periods=1).mean()
    return out

def compute_changes(df: pd.DataFrame) -> pd.DataFrame:
    """
    Add day-over-day percent change column 'pct_change'.
    """
    if df.empty:
        return df.copy()
    out = df.sort_values("date").reset_index(drop=True).copy()
    out["pct_change"] = out["rate"].pct_change() * 100.0
    return out
