# services/background_updater.py
import time
from datetime import datetime
from config import ALLOWED_SYMBOLS, INTERVAL
from services.chart_service import ChartService

def background_csv_updater():
    last_minute = datetime.now().minute
    while True:
        now = datetime.now()
        if now.minute != last_minute:
            print(f"Minute changed! Updating cache at {now.strftime('%Y-%m-%d %H:%M:%S')}")
            for symbol in ALLOWED_SYMBOLS:
                chart_service = ChartService(symbol, INTERVAL)
                try:
                    df = chart_service.load_or_fetch_data()
                    df = chart_service.update_cache_if_needed(df, time.time())
                except Exception as e:
                    print(f"Error updating {symbol} CSV: {e}")
            last_minute = now.minute
        time.sleep(1)
