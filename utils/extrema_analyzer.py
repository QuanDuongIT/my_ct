# utils/extrema_analyzer.py

import numpy as np
from scipy.signal import argrelextrema
import plotly.graph_objects as go


class ExtremaAnalyzer:
    @staticmethod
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
                start, end = 0, len(df) - 1
            else:
                if i == 0:
                    start = 0
                    end = (idxs[i + 1] + idx) // 2
                elif i == len(idxs) - 1:
                    start = (idxs[i - 1] + idx) // 2
                    end = len(df) - 1
                else:
                    start = (idxs[i - 1] + idx) // 2
                    end = (idxs[i + 1] + idx) // 2

            width = 0.5 + 1 * (df[ma_column].iloc[idx] - y_min) / y_range
            traces.append(go.Scatter(
                x=df["open_time"].iloc[start:end + 1],
                y=[df[ma_column].iloc[idx]] * (end - start + 1),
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

    @staticmethod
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
