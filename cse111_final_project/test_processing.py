import pandas as pd
from processing import compute_rolling, compute_changes

def test_compute_rolling_and_changes_on_small_series():
    df = pd.DataFrame({
        "date": pd.to_datetime(["2025-01-01","2025-01-02","2025-01-03","2025-01-04"]),
        "rate": [10.0, 11.0, 12.0, 14.0]
    })
    rolled = compute_rolling(df, window=3)
    assert "roll3" in rolled.columns or "roll7" in rolled.columns  # window name differs; verify presence
    # Manual check: last 3 values are 11,12,14 => mean = 12.333...
    # Because we didn't name roll3 explicitly above, re-run with default and custom window for assertion
    rolled3 = compute_rolling(df, window=3)
    assert abs(rolled3.iloc[-1]["roll3"] - (11.0+12.0+14.0)/3) < 1e-9

    changed = compute_changes(df)
    # pct_change on 2nd row: (11-10)/10 * 100 = 10%
    assert abs(changed.iloc[1]["pct_change"] - 10.0) < 1e-9
