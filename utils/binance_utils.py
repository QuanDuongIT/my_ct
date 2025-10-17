# utils/binance_utils.py

import requests
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from scipy.signal import argrelextrema
from plotly.subplots import make_subplots
import plotly.graph_objects as go
from plotly.io import to_html
import time
import os

# ===================
# 1. Lấy dữ liệu từ Binance
# ===================
def get_binance_klines(symbol="BTCUSDT", interval="1m", days=365, progress_file=None):
    url = "https://api.binance.com/api/v3/klines"
    end_time = int(datetime.now().timestamp() * 1000)
    start_time = int((datetime.now() - timedelta(days=days)).timestamp() * 1000)

    all_data = []
    total_ms = end_time - start_time
    fetched_ms = 0

    while start_time < end_time:
        params = {
            "symbol": symbol,
            "interval": interval,
            "startTime": start_time,
            "endTime": end_time,
            "limit": 1000
        }
        resp = requests.get(url, params=params)
        data = resp.json()

        if not data or isinstance(data, dict):
            break

        all_data += data
        last_time = data[-1][0]
        fetched_ms = last_time - (end_time - total_ms)

        # Ghi tiến độ (dựa trên thời gian đã tải)
        if progress_file:
            percent = min(int(fetched_ms / total_ms * 100), 100)
            with open(progress_file, "w") as f:
                f.write(str(percent))

        start_time = last_time + 1
        time.sleep(0.5)

    if not all_data:
        return pd.DataFrame()

    df = pd.DataFrame(all_data, columns=[
        "open_time", "open", "high", "low", "close", "volume",
        "close_time", "quote_asset_volume", "number_of_trades",
        "taker_buy_base_asset_volume", "taker_buy_quote_asset_volume", "ignore"
    ])

    df["open_time"] = pd.to_datetime(df["open_time"], unit="ms").dt.tz_localize('UTC').dt.tz_convert('Asia/Ho_Chi_Minh')
    df["close_time"] = pd.to_datetime(df["close_time"], unit="ms").dt.tz_localize('UTC').dt.tz_convert('Asia/Ho_Chi_Minh')

    df[["open", "high", "low", "close", "volume"]] = df[["open", "high", "low", "close", "volume"]].astype(float)
    return df

# ===================
# 2. Hàm thêm cực trị
# ===================
def add_extrema_traces(df, idxs, ma_column, color, label):
    if len(idxs) == 0:
        return []

    traces = []
    idxs = np.sort(idxs)

    y_min = df[ma_column].min()
    y_max = df[ma_column].max()
    y_range = y_max - y_min
    offset = y_range * 0.05

    for i, idx in enumerate(idxs):
        if len(idxs) == 1:
            start, end = 0, len(df)-1
        else:
            if i == 0:
                start = 0
                end = (idxs[i+1] + idx)//2
            elif i == len(idxs)-1:
                start = (idxs[i-1] + idx)//2
                end = len(df)-1
            else:
                start = (idxs[i-1] + idx)//2
                end = (idxs[i+1] + idx)//2

        width = 0.5 + 1 * (df[ma_column].iloc[idx] - y_min) / y_range
        traces.append(go.Scatter(
            x=df["open_time"].iloc[start:end+1],
            y=[df[ma_column].iloc[idx]] * (end-start+1),
            mode="lines",
            line=dict(color=color, width=width),
            name=f"{label} Horizontal",
            legendgroup=label
        ))

    for i, idx in enumerate(idxs):
        y_center = df[ma_column].iloc[idx]
        y0 = y_center - offset
        y1 = y_center + offset
        traces.append(go.Scatter(
            x=[df["open_time"].iloc[idx], df["open_time"].iloc[idx]],
            y=[y0, y1],
            mode="lines",
            line=dict(color=color, width=1.5),
            name=f"{label} Vertical",
            legendgroup=label,
            showlegend=i == 0
        ))

    return traces

# ===================
# 3. Vẽ biểu đồ Plotly và trả về HTML
# ===================
def plot_candlestick_plotly(df, symbol="BTCUSDT"):
    if df.empty:
        return "<p>Không có dữ liệu để hiển thị.</p>"

    df["MA7"] = df["close"].rolling(window=7).mean()
    df["MA25"] = df["close"].rolling(window=25).mean()
    df["MA99"] = df["close"].rolling(window=99).mean()

    idx_max7 = argrelextrema(df["MA7"].values, np.greater, order=5)[0]
    idx_min7 = argrelextrema(df["MA7"].values, np.less, order=5)[0]
    idx_max25 = argrelextrema(df["MA25"].values, np.greater, order=5)[0]
    idx_min25 = argrelextrema(df["MA25"].values, np.less, order=5)[0]
    idx_max99 = argrelextrema(df["MA99"].values, np.greater, order=5)[0]
    idx_min99 = argrelextrema(df["MA99"].values, np.less, order=5)[0]

    fig = make_subplots(
        rows=2, cols=1,
        shared_xaxes=True,
        row_heights=[0.85, 0.15],
        vertical_spacing=0.05,
        subplot_titles=(f"{symbol} Candlestick with MA7, MA25 & MA99", "Volume")
    )

    # Candlestick
    fig.add_trace(go.Candlestick(
        x=df["open_time"], open=df["open"], high=df["high"],
        low=df["low"], close=df["close"], name="Candlestick"
    ), row=1, col=1)

    # MA lines
    ma_info = [("MA7", "cyan"), ("MA25", "blue"), ("MA99", "red")]
    for ma, color in ma_info:
        fig.add_trace(go.Scatter(
            x=df["open_time"], y=df[ma],
            line=dict(color=color, width=1.5),
            name=ma, legendgroup=ma
        ), row=1, col=1)

    # Extrema
    extrema_info = [
        (idx_max7, "MA7", "cyan", "Max MA7"),
        (idx_min7, "MA7", "darkcyan", "Min MA7"),
        (idx_max25, "MA25", "green", "Max MA25"),
        (idx_min25, "MA25", "purple", "Min MA25"),
        (idx_max99, "MA99", "orange", "Max MA99"),
        (idx_min99, "MA99", "brown", "Min MA99")
    ]

    for idxs, ma, color, label in extrema_info:
        traces = add_extrema_traces(df, idxs, ma, color, label)
        for trace in traces:
            fig.add_trace(trace, row=1, col=1)

    # Volume
    fig.add_trace(go.Bar(
        x=df["open_time"], y=df["volume"],
        name="Volume", marker_color="gray"
    ), row=2, col=1)

    # Layout
    fig.update_layout(
        template="plotly_white",
        xaxis_rangeslider_visible=False,
        height=850,
        showlegend=True
    )

    # Auto zoom cuối cùng
    n_last = 60
    if len(df) > n_last:
        start_time = df["open_time"].iloc[-n_last]
        end_time = df["open_time"].iloc[-1]
        delta_x = end_time - start_time
        fig.update_xaxes(range=[start_time, end_time + delta_x * 0.2])

        df_last = df.iloc[-n_last:]
        y_center = df_last["close"].mean()
        y_min = df_last["low"].min()
        y_max = df_last["high"].max()
        y_range = y_max - y_min

        fig.update_yaxes(range=[
            y_center - y_range/2 * 1.1,
            y_center + y_range/2 * 1.1
        ], row=1, col=1)

        vol_max = df_last["volume"].max()
        fig.update_yaxes(range=[0, vol_max*1.2], row=2, col=1)

    # Trả HTML div
    return to_html(fig, full_html=False, include_plotlyjs='cdn')


# ===================
# 4. Hàm cập nhật dữ liệu
# ===================
def get_update_binance_klines(df, symbol="BTCUSDT", interval="1m"):
    if df.empty:
        return get_binance_klines(symbol, interval, days=1)

    last_time = int(df["open_time"].iloc[-1].timestamp() * 1000) + 1
    url = "https://api.binance.com/api/v3/klines"
    end_time = int(datetime.now().timestamp() * 1000)

    all_data = []
    while last_time < end_time:
        params = {
            "symbol": symbol,
            "interval": interval,
            "startTime": last_time,
            "endTime": end_time,
            "limit": 1000
        }
        resp = requests.get(url, params=params)
        data = resp.json()

        if not data or isinstance(data, dict):
            break

        all_data += data
        last_time = data[-1][0] + 1

    if not all_data:
        return df

    new_df = pd.DataFrame(all_data, columns=[
        "open_time", "open", "high", "low", "close", "volume",
        "close_time", "quote_asset_volume", "number_of_trades",
        "taker_buy_base_asset_volume", "taker_buy_quote_asset_volume", "ignore"
    ])

    # Chuyển kiểu và timezone mới cho new_df
    new_df["open_time"] = pd.to_datetime(new_df["open_time"], unit="ms")
    new_df["close_time"] = pd.to_datetime(new_df["close_time"], unit="ms")

    # Nếu chưa tz-aware thì localize UTC, rồi convert timezone
    if new_df["open_time"].dt.tz is None:
        new_df["open_time"] = new_df["open_time"].dt.tz_localize('UTC')
    new_df["open_time"] = new_df["open_time"].dt.tz_convert('Asia/Ho_Chi_Minh')

    if new_df["close_time"].dt.tz is None:
        new_df["close_time"] = new_df["close_time"].dt.tz_localize('UTC')
    new_df["close_time"] = new_df["close_time"].dt.tz_convert('Asia/Ho_Chi_Minh')

    new_df[["open", "high", "low", "close", "volume"]] = new_df[["open", "high", "low", "close", "volume"]].astype(float)

    # Còn dataframe cũ thì bạn không cần localize lại nữa vì nó đã có timezone rồi
    # Nên bỏ đoạn này (hoặc chỉ convert timezone nếu muốn)
    # df["open_time"] = pd.to_datetime(df["open_time"], unit="ms").dt.tz_localize('UTC').dt.tz_convert('Asia/Ho_Chi_Minh')
    # df["close_time"] = pd.to_datetime(df["close_time"], unit="ms").dt.tz_localize('UTC').dt.tz_convert('Asia/Ho_Chi_Minh')

    df_updated = pd.concat([df, new_df], ignore_index=True)
    df_updated.drop_duplicates(subset="open_time", inplace=True)
    df_updated.reset_index(drop=True, inplace=True)

    return df_updated

# ===================
# 5. Tính lại MA và cực trị
# ===================
def recalc_ma_and_extrema(df):
    df["MA7"] = df["close"].rolling(window=7).mean()
    df["MA25"] = df["close"].rolling(window=25).mean()
    df["MA99"] = df["close"].rolling(window=99).mean()

    extrema = {
        "idx_max7": argrelextrema(df["MA7"].values, np.greater, order=5)[0],
        "idx_min7": argrelextrema(df["MA7"].values, np.less, order=5)[0],
        "idx_max25": argrelextrema(df["MA25"].values, np.greater, order=5)[0],
        "idx_min25": argrelextrema(df["MA25"].values, np.less, order=5)[0],
        "idx_max99": argrelextrema(df["MA99"].values, np.greater, order=5)[0],
        "idx_min99": argrelextrema(df["MA99"].values, np.less, order=5)[0]
    }

    return df, extrema
