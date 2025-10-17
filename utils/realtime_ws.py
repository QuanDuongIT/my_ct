import threading
import json
from datetime import datetime
from websocket import WebSocketApp

class BinanceWebSocketClient:
    def __init__(self, symbols=["btcusdt"], interval="1m", limit=300):
        self.symbols = [sym.lower() for sym in symbols]  # Danh sách nhiều symbol
        self.interval = interval
        self.limit = limit
        self.ws_clients = {}
        self.price_data = {sym: [] for sym in self.symbols}  # Dữ liệu giá theo từng symbol

    def _on_message(self, symbol):
        def _handler(ws, message):
            data = json.loads(message)
            kline = data.get("k", {})

            candlestick = {
                "time": datetime.fromtimestamp(kline["t"] / 1000).strftime("%Y-%m-%d %H:%M:%S"),
                "open": float(kline["o"]),
                "high": float(kline["h"]),
                "low": float(kline["l"]),
                "close": float(kline["c"]),
                "volume": float(kline["v"])
            }

            if self.price_data[symbol] and self.price_data[symbol][-1]["time"] == candlestick["time"]:
                self.price_data[symbol][-1] = candlestick
            else:
                self.price_data[symbol].append(candlestick)

            if len(self.price_data[symbol]) > self.limit:
                self.price_data[symbol].pop(0)
        return _handler

    def _on_error(self, ws, error):
        print(f"[ERROR] {error}")

    def _on_close(self, ws, close_status_code, close_msg):
        print(f"[CLOSED] Code: {close_status_code}, Message: {close_msg}")

    def _on_open(self, ws):
        print("[OPEN] Connection established")

    def _run_ws(self, symbol):
        endpoint = f"wss://fstream.binance.com/ws/{symbol}@kline_{self.interval}"
        ws = WebSocketApp(
            endpoint,
            on_open=self._on_open,
            on_message=self._on_message(symbol),
            on_error=self._on_error,
            on_close=self._on_close
        )
        self.ws_clients[symbol] = ws
        ws.run_forever()

    def start(self):
        for symbol in self.symbols:
            thread = threading.Thread(target=self._run_ws, args=(symbol,))
            thread.daemon = True
            thread.start()

    def get_latest_prices(self, symbol=None):
        if symbol:
            symbol = symbol.lower()
            return self.price_data.get(symbol, [])
        return self.price_data
