import requests
import pandas as pd
from typing import Dict, Tuple

def fetch_timeframe(url: str, access_key: str, source: str, quote: str,
                    start_date: str, end_date: str, timeout: int = 10) -> Dict:
    """
    Call exchangerate.host /timeframe endpoint with proper query params.
    Returns the raw JSON payload (dict). Raises a ValueError with a friendly message
    if the response indicates a failure or an unexpected shape.
    """
    params = {
        "access_key": access_key,
        "start_date": start_date,
        "end_date": end_date,
        "source": source,
        "currencies": quote,
    }

    try:
        r = requests.get(url, params=params, timeout=timeout)
        r.raise_for_status()
    except requests.exceptions.RequestException as e:
        raise ValueError(
            f"Network error while contacting FX API: {e}. "
            "Check your internet connection or try again later."
        ) from e

    try:
        payload = r.json()
    except ValueError as e:
        raise ValueError("FX API returned a non-JSON response.") from e

    # Friendly validation of common error shapes
    if not isinstance(payload, dict):
        raise ValueError("FX API returned an unexpected response format (not a JSON object).")

    # currencylayer-style error block
    if payload.get("success") is False:
        err = payload.get("error") or {}
        code = err.get("code", "unknown")
        info = err.get("info", "No further information.")
        raise ValueError(f"FX API reported an error (code {code}): {info}")

    if payload.get("timeframe") is not True:
        raise ValueError("FX API response did not indicate a timeframe result.")

    quotes = payload.get("quotes")
    if not isinstance(quotes, dict) or not quotes:
        # Not catastrophic: return empty payload but warn the caller
        raise ValueError("FX API returned an empty or missing 'quotes' object for the selected dates/symbols.")

    return payload


def timeframe_payload_to_df(payload: Dict, source: str, quote: str) -> pd.DataFrame:
    """
    Convert the /timeframe payload to a tidy DataFrame: columns [date, rate].
    The payload.quotes is like:
      {
        "2025-09-01": {"USDGHS": 11.89},
        "2025-09-02": {"USDGHS": 11.74},
        ...
      }
    We compute the key as f"{source}{quote}" (e.g., "USDGHS").
    Missing days are skipped.
    """
    if not isinstance(payload, dict):
        return pd.DataFrame(columns=["date", "rate"])

    quotes = payload.get("quotes") or {}
    if not isinstance(quotes, dict) or not quotes:
        return pd.DataFrame(columns=["date", "rate"])

    key = f"{source}{quote}"
    rows = []
    # sort by date keys so output is ordered
    for datestr in sorted(quotes.keys()):
        day_obj = quotes.get(datestr) or {}
        val = day_obj.get(key)
        if val is None:
            continue
        rows.append({"date": pd.to_datetime(datestr, errors="coerce"), "rate": float(val)})

    df = pd.DataFrame(rows, columns=["date", "rate"])
    if not df.empty:
        df = df.dropna(subset=["date"]).sort_values("date").reset_index(drop=True)
    return df
