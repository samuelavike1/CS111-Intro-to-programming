from pathlib import Path

MYSQL_HOST = "127.0.0.1"
MYSQL_PORT = 3306
MYSQL_DB = "fxdb"
MYSQL_USER = "root"
MYSQL_PASS = "2267"


FX_TIMEFRAME_URL = "https://api.exchangerate.host/timeframe"
FX_ACCESS_KEY = "d486454a762f05997fdff11d3240962a"
FX_SOURCE = "USD"
FX_QUOTE  = "GHS"

OUT_DIR = Path("reports")
OUT_DIR.mkdir(parents=True, exist_ok=True)

