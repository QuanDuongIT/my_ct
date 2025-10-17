# services/chart_service.py
import os
import time
import pandas as pd
from config import DATA_DIR, CACHE_UPDATE_SECONDS, csv_locks, ALLOWED_SYMBOLS
from utils.binance_fetcher import BinanceDataFetcher
from utils.extrema_analyzer import ExtremaAnalyzer
from utils.candlestick_plotter import CandlestickPlotter

# Global cache maps
df_cache_map = {}
last_updated_map = {}

class ChartService:
    def __init__(self, symbol, interval="1m"):
        self.symbol = symbol.upper()
        self.interval = interval
        self.csv_path = os.path.join(DATA_DIR, f"{self.symbol}.csv")
        self.fetcher = BinanceDataFetcher(self.symbol, self.interval)

    def load_or_fetch_data(self):
        if os.path.exists(self.csv_path):
            df = pd.read_csv(self.csv_path, parse_dates=["open_time", "close_time"])
        else:
            df = self.fetcher.get_binance_klines(days=5*365)
            df.to_csv(self.csv_path, index=False)
        return df

    def update_cache_if_needed(self, df, now):
        last_updated = last_updated_map.get(self.symbol, 0)
        if now - last_updated >= CACHE_UPDATE_SECONDS:
            lock = csv_locks.get(self.symbol)
            if lock:
                with lock:
                    df = self.fetcher.get_update_binance_klines(df)
                    df.to_csv(self.csv_path, index=False)
                    last_updated_map[self.symbol] = now
        df_cache_map[self.symbol] = df
        return df

    def process_data(self):
        now = time.time()
        df = self.load_or_fetch_data()
        df, extrema = ExtremaAnalyzer.recalc_ma_and_extrema(df)
        last_index = df.index[-1]
        is_last_candle_extrema = any(last_index == x for key in extrema for x in extrema[key])
        chart_html = CandlestickPlotter.plot_candlestick_plotly(df, self.symbol)
        return chart_html, is_last_candle_extrema

    def get_candlestick_data(self):
        now = time.time()
        df = self.load_or_fetch_data()
        # df = self.update_cache_if_needed(df, now)
        df['time'] = df['open_time'].dt.strftime('%Y-%m-%d %H:%M:%S')
        candle_data = df[['time', 'open', 'high', 'low', 'close']].to_dict(orient='records')
        return candle_data
