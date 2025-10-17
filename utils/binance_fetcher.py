import requests
import pandas as pd
from datetime import datetime, timedelta
import time
from tqdm import tqdm

class BinanceDataFetcher:
    def __init__(self, symbol="BTCUSDT", interval="1m"):
        self.symbol = symbol
        self.interval = interval
        self.base_url = "https://fapi.binance.com/fapi/v1/klines"
        self.request_delay = 0.6

    def get_binance_klines(self, days=365, progress_file=None):
        end_time = int(datetime.now().timestamp() * 1000)
        start_time = int((datetime.now() - timedelta(days=days)).timestamp() * 1000)
        all_data = []

        total_ms = end_time - start_time
        fetched_ms = 0

        pbar = tqdm(total=total_ms, unit="ms", desc="Fetching Binance Klines")

        while start_time < end_time:
            params = {
                "symbol": self.symbol,
                "interval": self.interval,
                "startTime": start_time,
                "endTime": end_time,
                "limit": 1000
            }
            resp = requests.get(self.base_url, params=params)
            data = resp.json()

            if not data or isinstance(data, dict):
                break

            all_data += data
            last_time = data[-1][0]

            step_ms = last_time - start_time
            fetched_ms += step_ms
            pbar.update(step_ms)

            if progress_file:
                percent = min(int(fetched_ms / total_ms * 100), 100)
                with open(progress_file, "w") as f:
                    f.write(str(percent))

            start_time = last_time + 1
            time.sleep(self.request_delay)

        pbar.close()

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

    def get_update_binance_klines(self, df):
        if df.empty:
            return self.get_binance_klines(days=1)

        # ✅ KHÔNG cộng +1 để đảm bảo lấy lại đúng nến cuối
        last_time = int(df["open_time"].iloc[-1].timestamp() * 1000)
        end_time = int(datetime.now().timestamp() * 1000)
        all_data = []

        while last_time < end_time:
            params = {
                "symbol": self.symbol,
                "interval": self.interval,
                "startTime": last_time,
                "endTime": end_time,
                "limit": 1000
            }
            resp = requests.get(self.base_url, params=params)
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

        new_df["open_time"] = pd.to_datetime(new_df["open_time"], unit="ms").dt.tz_localize('UTC').dt.tz_convert('Asia/Ho_Chi_Minh')
        new_df["close_time"] = pd.to_datetime(new_df["close_time"], unit="ms").dt.tz_localize('UTC').dt.tz_convert('Asia/Ho_Chi_Minh')
        new_df[["open", "high", "low", "close", "volume"]] = new_df[["open", "high", "low", "close", "volume"]].astype(float)

        # ✅ Gộp và ghi đè đúng các nến trùng 'open_time'
        df_updated = pd.concat([df, new_df], ignore_index=True)
        df_updated.sort_values("open_time", inplace=True)
        df_updated.drop_duplicates(subset="open_time", keep="last", inplace=True)
        df_updated.reset_index(drop=True, inplace=True)

        return df_updated
    
    def get_binance_klines_by_time(self, start_time: datetime):
        start_ms = int(start_time.timestamp() * 1000)
        end_ms = int(datetime.now().timestamp() * 1000)
        all_data = []

        while start_ms < end_ms:
            params = {
                "symbol": self.symbol,
                "interval": self.interval,
                "startTime": start_ms,
                "endTime": end_ms,
                "limit": 1000
            }
            resp = requests.get(self.base_url, params=params)
            data = resp.json()

            if not data or isinstance(data, dict):
                break

            all_data += data
            start_ms = data[-1][0] + 1
            time.sleep(self.request_delay)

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