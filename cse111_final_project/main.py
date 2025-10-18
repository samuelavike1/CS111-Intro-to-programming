import argparse
from pathlib import Path
from datetime import date, timedelta

from config import (
    OUT_DIR,
    FX_TIMEFRAME_URL, FX_ACCESS_KEY, FX_SOURCE, FX_QUOTE,
    MYSQL_HOST, MYSQL_PORT, MYSQL_USER, MYSQL_PASS, MYSQL_DB
)
from internet import fetch_timeframe, timeframe_payload_to_df
from dbread import connect_mysql, ensure_schema, upsert_rates, read_rates
from processing import compute_rolling, compute_changes
from outputs import write_csv, plot_timeseries, plot_rolling

def _default_dates(days: int = 30):
    end = date.today()
    start = end - timedelta(days=days - 1)
    return start.isoformat(), end.isoformat()

def run(date_from: str | None = None, date_to: str | None = None, days: int = 30) -> int:
    if not date_from or not date_to:
        date_from, date_to = _default_dates(days)

    # 1) Internet fetch with friendly error handling
    try:
        payload = fetch_timeframe(
            FX_TIMEFRAME_URL, FX_ACCESS_KEY, FX_SOURCE, FX_QUOTE, date_from, date_to
        )
        api_df = timeframe_payload_to_df(payload, FX_SOURCE, FX_QUOTE)
    except ValueError as e:
        print(f"[Warning] FX fetch failed: {e}")
        api_df = None  # continue; we might still have historical data in DB

    # 2) DB work (ensure schema + upsert if we got fresh data)
    try:
        conn = connect_mysql(MYSQL_HOST, MYSQL_PORT, MYSQL_USER, MYSQL_PASS, MYSQL_DB)
    except Exception as e:
        print(f"[Error] Could not connect to MySQL: {e}")
        print("-> Verify MySQL is running and your credentials in config.py are correct.")
        return 1

    try:
        ensure_schema(conn)
    except Exception as e:
        print(f"[Error] Failed to ensure DB schema: {e}")
        conn.close()
        return 1

    if api_df is not None and not api_df.empty:
        try:
            count = upsert_rates(conn, api_df, FX_SOURCE, FX_QUOTE)
            print(f"[Info] Upserted/updated {count} FX rows into DB.")
        except Exception as e:
            print(f"[Warning] Failed to upsert FX rows into DB: {e}")
            # Continue to read what we do have

    # 3) Read canonical series from DB for the chosen window
    try:
        db_df = read_rates(conn, FX_SOURCE, FX_QUOTE, date_from, date_to)
    except Exception as e:
        print(f"[Error] Failed to read FX rates from DB: {e}")
        conn.close()
        return 1
    finally:
        try:
            conn.close()
        except Exception:
            pass

    if db_df.empty:
        print("[Info] No FX data available for the requested window.")
        if api_df is None:
            print("-> The internet fetch failed and DB has no data for these dates.")
        else:
            print("-> The API returned no rows for these dates/symbols and DB has none saved.")
        print("Tips: Check your dates, source/quote in config.py, or try a different window.")
        return 0

    # 4) Analytics with pandas (never crash on empty)
    try:
        rolled = compute_rolling(db_df, window=7)
        final_df = compute_changes(rolled)
    except Exception as e:
        print(f"[Error] Failed during pandas processing: {e}")
        return 1

    # 5) Outputs (CSV + charts) with safe guards
    try:
        write_csv(final_df, OUT_DIR / "fx_rates.csv")
        plot_timeseries(final_df, OUT_DIR / "timeseries.png")
        plot_rolling(final_df, OUT_DIR / "rolling.png")
    except Exception as e:
        print(f"[Warning] Failed to write one or more outputs: {e}")

    # 6) Small console summary
    first = final_df['date'].min()
    last = final_df['date'].max()
    nrows = len(final_df)
    latest_rate = float(final_df.iloc[-1]['rate'])
    print("Done.")
    print(f"Range: {first.date()} → {last.date()} | rows: {nrows} | latest {FX_SOURCE}/{FX_QUOTE}: {latest_rate}")
    print("CSV:", (OUT_DIR / "fx_rates.csv").resolve())
    print("Charts:", (OUT_DIR / "timeseries.png").resolve(), (OUT_DIR / "rolling.png").resolve())
    return 0

def main():
    parser = argparse.ArgumentParser(description="Currency Tracker Dashboard (timeframe endpoint)")
    parser.add_argument("--from", dest="date_from", default=None, help="Start date (YYYY-MM-DD)")
    parser.add_argument("--to", dest="date_to", default=None, help="End date (YYYY-MM-DD)")
    parser.add_argument("--days", dest="days", type=int, default=30, help="If no dates, last N days (default 30)")
    args = parser.parse_args()
    return run(args.date_from, args.date_to, args.days)

if __name__ == "__main__":
    raise SystemExit(main())
