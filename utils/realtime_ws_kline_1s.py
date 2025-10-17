# utils/realtime_ws_kline_1s.py

from websocket import WebSocketApp
import threading
import json
from datetime import datetime

# Dữ liệu giá lưu tại đây (danh sách các dict)
price_data = []

def on_message(ws, message):
    data = json.loads(message)
    kline = data.get("k", {})
    close_price = float(kline["c"])
    ts = datetime.fromtimestamp(kline["t"] / 1000)
    
    price_data.append({
        "time": ts.strftime("%H:%M:%S"),
        "price": close_price
    })

    # Giới hạn chỉ giữ 300 điểm (5 phút nếu 1s/candle)
    if len(price_data) > 300:
        price_data.pop(0)

def on_open(ws):
    payload = {
        "method": "SUBSCRIBE",
        "params": ["btcusdt@kline_1s"],
        "id": 1
    }
    ws.send(json.dumps(payload))

def run_ws():
    ws = WebSocketApp(
        "wss://stream.binance.com:9443/ws/btcusdt@kline_1s",
        on_open=on_open,
        on_message=on_message
    )
    ws.run_forever()

# Hàm khởi động WebSocket trong luồng nền
def start_ws_thread():
    t = threading.Thread(target=run_ws)
    t.daemon = True
    t.start()
