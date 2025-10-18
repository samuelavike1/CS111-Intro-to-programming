# 💱 Currency Tracker


The app retrieves daily FX rates for a chosen date range, upserts them into MySQL, reads the canonical time series back, computes a 7-day rolling mean and day-over-day % change, then writes a CSV and two charts.

---

## 🗂 Project Layout

```
cse111_final_project/
  config.py
  internet.py
  dbread.py
  processing.py
  outputs.py
  main.py
  test_internet.py
  test_processing.py
  requirements.txt
  schema.sql
  README.md
```

---

## 🧩 Prerequisites

- **Python 3.10 +** (works fine on 3.11–3.13)
- **MySQL** (Workbench or Server) running locally
- **API key** for [`exchangerate.host`](https://exchangerate.host/#/#docs) (APILayer currencylayer) supporting the `/timeframe` endpoint

---

## ⚙️ 1. Create and Configure the Database
I used MySQL DBMS for this project.

1. Open **MySQL Workbench** and connect to your instance.
2. Create the database once:

   ```sql
   CREATE DATABASE IF NOT EXISTS fxdb;
   ```

3. In `config.py`, set MySQL credentials:

   ```python
   MYSQL_HOST = "127.0.0.1"
   MYSQL_PORT = 3306
   MYSQL_DB   = "fxdb"
   MYSQL_USER = "root"
   MYSQL_PASS = "db_password"
   ```

> You **don’t** need to create tables manually — the app calls `ensure_schema()` to create `fx_rates` if it doesn’t exist.

---


## 📦 2. Install Python Dependencies

Use a virtual environment.

```bash

python -m venv .venv

>>> Windows PowerShell
.venv\Scripts\Activate.ps1

>>> or Git Bash / macOS / Linux
source .venv/Scripts/activate

pip install -r requirements.txt
```

`requirements.txt` includes:

```
requests
pandas
matplotlib
mysql-connector-python
pytest
```

---

##  3. Run the Tests

```bash

pytest -q
```

Expected output:

```
..                                                                                 [100%]
2 passed in 2.0s
```

✅ `test_internet.py` → validates /timeframe payload shaping  
✅ `test_processing.py` → validates rolling mean + % change

---

##  4. Run the App

**Option A — Specific Dates**

```bash

python main.py --from 2025-09-01 --to 2025-10-10
```

**Option B — Default (Last 30 Days)**

```bash

python main.py
```

### What Happens

1. Calls `/timeframe`  
2. Upserts rows to MySQL (`fx_rates` table)  
3. Reads back selected date window  
4. Computes `roll7` and `pct_change`  
5. Writes results to `reports/`  

**Outputs**

```
reports/fx_rates.csv
reports/timeseries.png 
reports/rolling.png     
```

**Sample Console Output**

```
[Info] Upserted/updated 40 FX rows into DB.
Done.
Range: 2025-09-01 → 2025-10-10 | rows: 40 | latest USD/GHS: 12.209901
CSV: C:\...\reports\fx_rates.csv
Charts: C:\...\reports\timeseries.png C:\...\reports\rolling.png
```

---

## 5. Troubleshooting

| Problem | Likely Fix |
|----------|-------------|
| ⚠️ “FX fetch failed” | Check API key in `config.py`;  try different date window. |
| ❌ “MySQL connection error” | Ensure MySQL is running; credentials correct; `CREATE DATABASE fxdb;`. |
| ⚠️ “No data available” | The API returned empty rows; adjust date range or currency pair. |
| 📉 “Charts missing” | Ensure `reports/` exists and is writable; verify `matplotlib` installed. |

---

## 6. How the Code Is Organized

| File | Purpose |
|------|----------|
| **`internet.py`** | `fetch_timeframe()` calls API and validates JSON.<br>`timeframe_payload_to_df()` converts quotes to tidy DataFrame. |
| **`dbread.py`** | `connect_mysql()`, `ensure_schema()`, `upsert_rates()`, `read_rates()` manage database I/O. |
| **`processing.py`** | `compute_rolling()` adds 7-day moving average.<br>`compute_changes()` adds day-over-day % change. |
| **`outputs.py`** | `write_csv()`, `plot_timeseries()`, `plot_rolling()` export reports and charts. |
| **`main.py`** | Orchestrates the pipeline and prints status messages. |

---

## 7. Optional: Manual Table Creation

If you prefer manual setup:

```sql
CREATE DATABASE IF NOT EXISTS fxdb;
USE fxdb;

CREATE TABLE IF NOT EXISTS fx_rates (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  base_ccy   CHAR(3) NOT NULL,
  quote_ccy  CHAR(3) NOT NULL,
  rate_date  DATE    NOT NULL,
  rate_value DECIMAL(18,8) NOT NULL,
  UNIQUE KEY uq_fx (base_ccy, quote_ccy, rate_date)
);
```

---