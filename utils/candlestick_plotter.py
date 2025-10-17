# utils/candlestick_plotter.py

import pandas as pd
from plotly.subplots import make_subplots
import plotly.graph_objects as go
from plotly.io import to_html
from utils.extrema_analyzer import ExtremaAnalyzer
from scipy.signal import argrelextrema
import numpy as np

class CandlestickPlotter:
    @staticmethod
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

        fig.add_trace(go.Candlestick(
            x=df["open_time"], open=df["open"], high=df["high"],
            low=df["low"], close=df["close"], name="Candlestick"
        ), row=1, col=1)

        ma_info = [("MA7", "cyan"), ("MA25", "blue"), ("MA99", "red")]
        for ma, color in ma_info:
            fig.add_trace(go.Scatter(
                x=df["open_time"], y=df[ma],
                line=dict(color=color, width=1.5),
                name=ma, legendgroup=ma
            ), row=1, col=1)

        extrema_info = [
            (idx_max7, "MA7", "cyan", "Max MA7"),
            (idx_min7, "MA7", "darkcyan", "Min MA7"),
            (idx_max25, "MA25", "green", "Max MA25"),
            (idx_min25, "MA25", "purple", "Min MA25"),
            (idx_max99, "MA99", "orange", "Max MA99"),
            (idx_min99, "MA99", "brown", "Min MA99")
        ]

        for idxs, ma, color, label in extrema_info:
            traces = ExtremaAnalyzer.add_extrema_traces(df, idxs, ma, color, label)
            for trace in traces:
                fig.add_trace(trace, row=1, col=1)

        fig.add_trace(go.Bar(
            x=df["open_time"], y=df["volume"],
            name="Volume", marker_color="gray"
        ), row=2, col=1)

        fig.update_layout(
            template="plotly_white",
            xaxis_rangeslider_visible=False,
            height=850,
            showlegend=True
        )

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
                y_center - y_range / 2 * 1.1,
                y_center + y_range / 2 * 1.1
            ], row=1, col=1)

            vol_max = df_last["volume"].max()
            fig.update_yaxes(range=[0, vol_max * 1.2], row=2, col=1)

        return to_html(fig, full_html=False, include_plotlyjs='cdn')
