import mysql.connector as mysql
import pandas as pd

def connect_mysql(host: str, port: int, user: str, password: str, db: str):
    return mysql.connect(host=host, port=port, user=user, password=password, database=db)

def ensure_schema(conn) -> None:
    """
    Create database table if it doesn't exist.
    Schema: daily FX rate per (base, quote, date)
    """
    q = """
    CREATE TABLE IF NOT EXISTS fx_rates (
      id BIGINT PRIMARY KEY AUTO_INCREMENT,
      base_ccy   CHAR(3) NOT NULL,
      quote_ccy  CHAR(3) NOT NULL,
      rate_date  DATE    NOT NULL,
      rate_value DECIMAL(18,8) NOT NULL,
      UNIQUE KEY uq_fx (base_ccy, quote_ccy, rate_date)
    )
    """
    cur = conn.cursor()
    cur.execute(q)
    conn.commit()
    cur.close()

def upsert_rates(conn, rates_df: pd.DataFrame, base: str, quote: str) -> int:
    """
    Insert or update rows. Returns number of upserts.
    """
    if rates_df.empty:
        return 0
    cur = conn.cursor()
    sql = """
    INSERT INTO fx_rates (base_ccy, quote_ccy, rate_date, rate_value)
    VALUES (%s, %s, %s, %s)
    ON DUPLICATE KEY UPDATE rate_value = VALUES(rate_value)
    """
    params = [(base, quote, d.date(), float(v)) for d, v in zip(rates_df["date"], rates_df["rate"])]
    cur.executemany(sql, params)
    conn.commit()
    count = cur.rowcount
    cur.close()
    return count

def read_rates(conn, base: str, quote: str, date_from: str, date_to: str) -> pd.DataFrame:
    """
    Read time-series rates for a window.
    """
    q = """
    SELECT rate_date AS date, rate_value AS rate
    FROM fx_rates
    WHERE base_ccy=%s AND quote_ccy=%s
      AND rate_date >= %s AND rate_date <= %s
    ORDER BY rate_date
    """
    df = pd.read_sql(q, conn, params=[base, quote, date_from, date_to])
    # Ensure consistent dtypes
    df["date"] = pd.to_datetime(df["date"])
    df["rate"] = pd.to_numeric(df["rate"])
    return df
