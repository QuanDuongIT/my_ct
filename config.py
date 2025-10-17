# config.py
import os
import threading

# ALLOWED_SYMBOLS = ["BTCUSDT", "ETHUSDT", "XRPUSDT", "BNBUSDT", "SOLUSDT"]
# allowed_symbols = ["btcusdt", "ethusdt", "xrpusdt", "bnbusdt", "solusdt"]
# DEFAULT_SYMBOL = "BTCUSDT"


ALLOWED_SYMBOLS = ["SOLUSDT"]
allowed_symbols = ["solusdt"]
DEFAULT_SYMBOL = "SOLUSDT"

INTERVAL = "1m"
CACHE_UPDATE_SECONDS = 60
DATA_DIR = "data"

# Locks for CSV per symbol
csv_locks = {symbol: threading.Lock() for symbol in ALLOWED_SYMBOLS}

ALLOWED_INTERVALS = {
    "1m", "3m", "5m", "15m", "30m",
    "1h", "2h", "4h", "6h", "8h", "12h",
    "1d", "3d",
    "1w", "1M"
}