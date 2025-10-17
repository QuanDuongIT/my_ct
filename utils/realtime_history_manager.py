import pandas as pd
from datetime import datetime
from threading import Lock
from flask import Flask, jsonify
import logging

from utils.binance_fetcher import BinanceDataFetcher

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

app = Flask(__name__)

class RealtimeWithHistoryManager:
    def __init__(self, symbol="BTCUSDT", interval="1m"):
        self.symbol = symbol.upper()
        self.interval = interval
        self.fetcher = BinanceDataFetcher(self.symbol, self.interval)

        self.realtime_buffer = []
        self.history_df = pd.DataFrame()
        self.lock = Lock()

    def update_realtime(self, candle: dict):
        with self.lock:
            logger.debug(f"[RealtimeWithHistoryManager] Appending real-time candle: {candle}")
            self.realtime_buffer.append(candle)

    def load_history(self):
        with self.lock:
            if self.history_df.empty:
                logger.debug("[RealtimeWithHistoryManager] Loading initial history data...")
                self.history_df = self.fetcher.get_binance_klines(days=1)
                logger.debug(f"[RealtimeWithHistoryManager] Loaded {len(self.history_df)} history rows")

    def _parse_time(self, time_str: str):
        try:
            today = datetime.now().date()
            dt = datetime.strptime(f"{today} {time_str}", "%Y-%m-%d %H:%M:%S")
            return dt
        except Exception as e:
            logger.error(f"Failed to parse time string '{time_str}': {e}")
            raise

    def get_history_and_realtime(self):
        with self.lock:
            self.load_history()

            # Lấy dữ liệu lịch sử dạng dict list
            history_data = []
            if not self.history_df.empty:
                history_data = self.history_df[["open_time", "open", "high", "low", "close"]].copy()
                history_data["open_time"] = history_data["open_time"].astype(str)  # chuyển datetime sang string
                history_data = history_data.to_dict(orient="records")

            # Lấy dữ liệu realtime dạng dict list
            realtime_data = self.realtime_buffer.copy()

            return {
                "history": history_data,
                "realtime": realtime_data,
            }

