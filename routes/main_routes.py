# routes/main_routes.py
from flask import Blueprint, render_template, request, jsonify
from config import ALLOWED_SYMBOLS, DEFAULT_SYMBOL, INTERVAL, ALLOWED_INTERVALS, allowed_symbols
from services.chart_service import ChartService
from utils.realtime_ws import BinanceWebSocketClient
from utils.binance_fetcher import BinanceDataFetcher
from datetime import datetime, timedelta

main_bp = Blueprint('main', __name__)
ws_client = BinanceWebSocketClient(symbols=allowed_symbols)
ws_client.start()

@main_bp.route("/")
def home():
    return render_template("index.html", symbols=ALLOWED_SYMBOLS, default_symbol=DEFAULT_SYMBOL)

@main_bp.route("/chart")
def chart():
    symbol = request.args.get("symbol", DEFAULT_SYMBOL).upper()
    if symbol not in ALLOWED_SYMBOLS:
        symbol = DEFAULT_SYMBOL

    return render_template(
        "chart.html",
        symbol=symbol,
        symbols=ALLOWED_SYMBOLS
    )

@main_bp.route("/api/candles")
def api_get_candles():
    symbol = request.args.get("symbol", DEFAULT_SYMBOL).upper()
    if symbol not in ALLOWED_SYMBOLS:
        return jsonify({"error": "Invalid symbol"}), 400

    service = ChartService(symbol, INTERVAL)
    candle_data = service.get_candlestick_data()
    return jsonify(candle_data[-20:]) 

@main_bp.route("/realtime")
def realtime_page():
    symbol = request.args.get("symbol", DEFAULT_SYMBOL).upper()
    if symbol not in ALLOWED_SYMBOLS:
        symbol = DEFAULT_SYMBOL

    service = ChartService(symbol, INTERVAL)
    chart_html, has_new_extrema = service.process_data()

    return render_template(
        "realtime_ws.html",
        symbol=symbol,
        symbols=ALLOWED_SYMBOLS,
        chart_html=chart_html,
        has_new_extrema=has_new_extrema
    )

@main_bp.route("/prices")
def get_prices():
    symbol = request.args.get("symbol", "").lower()
    if symbol:
        prices = ws_client.get_latest_prices(symbol)
        if not prices:
            return jsonify({"error": "Symbol not found"}), 404
        return jsonify({symbol: prices})
    else:
        return jsonify(ws_client.get_latest_prices())

@main_bp.route("/api/binance-candles")
def api_get_binance_candles():
    symbol = request.args.get("symbol", DEFAULT_SYMBOL).upper()
    interval = request.args.get("interval", "1m")
    minutes = request.args.get("minutes")
    hours = request.args.get("hours")
    days = request.args.get("days")

    if symbol not in ALLOWED_SYMBOLS:
        return jsonify({"error": "Invalid symbol"}), 400
    
    if interval not in ALLOWED_INTERVALS:
            return jsonify({"error": "Invalid interval"}), 400
    # Ưu tiên minutes > days nếu cả hai đều có
    if minutes:
        try:
            minutes = int(minutes)
            start_time = datetime.now() - timedelta(minutes=minutes)
        except ValueError:
            return jsonify({"error": "Invalid minutes parameter"}), 400
    elif hours:
        try:
            hours = int(hours)
            start_time = datetime.now() - timedelta(hours=hours)
        except ValueError:
            return jsonify({"error": "Invalid hours parameter"}), 400
    else:
        try:
            days = int(days) if days else 2
            start_time = datetime.now() - timedelta(days=days)
        except ValueError:
            return jsonify({"error": "Invalid days parameter"}), 400

    fetcher = BinanceDataFetcher(symbol=symbol, interval=interval)
    df = fetcher.get_binance_klines_by_time(start_time=start_time)

    if df.empty:
        return jsonify({"error": "No data fetched from Binance"}), 500

    df['time'] = df['open_time'].dt.strftime('%Y-%m-%d %H:%M:%S')
    candle_data = df[['time', 'open', 'high', 'low', 'close','volume']].to_dict(orient='records')

    return jsonify(candle_data)
