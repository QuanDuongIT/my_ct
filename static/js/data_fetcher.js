import { MAX_CANDLES } from "./chart_manager.js";

export class ChartDataManager {
    constructor(renderer) {
        this.renderer = renderer;
        this.candleData = [];
        this.binanceData = [];
    }

    async loadInitialChart(symbol) {
        this.candleData = [];
        this.binanceData = [];
        this.renderer.resetZoom();
        await this.logBinanceAndPrices(symbol, "1m", MAX_CANDLES);
    }

    async fetchRealtimeData(symbol) {
        try {
            await this.logBinanceAndPrices(symbol, "1m", MAX_CANDLES);
        } catch (error) {
            console.error("Lỗi fetchRealtimeData:", error);
        }
    }

    async logBinanceAndPrices(symbol, interval = "1m", minutes = 5) {
        if (this.binanceData.length === 0) {
            try {
                const binanceUrl = `/api/binance-candles?symbol=${symbol}&interval=${interval}&minutes=${minutes}`;
                const binanceRes = await fetch(binanceUrl);
                this.binanceData = await binanceRes.json();
            } catch (err) {
                console.error("❌ Lỗi khi gọi /api/binance-candles:", err);
                return;
            }
        }

        let pricesData = [];
        try {
            const pricesUrl = `/prices?symbol=${symbol}`;
            const pricesRes = await fetch(pricesUrl);
            const rawPrices = await pricesRes.json();
            pricesData = rawPrices[symbol.toLowerCase()] || [];
        } catch (err) {
            console.error("❌ Lỗi khi gọi /prices:", err);
            return;
        }

        if (this.binanceData.length === 0 || pricesData.length === 0) {
            console.warn("⚠️ Không đủ dữ liệu để hợp nhất.");
            return;
        }

        const lastCandle = this.binanceData[this.binanceData.length - 1];
        const lastTime = lastCandle.time;

        for (const realtimeCandle of pricesData) {
            if (realtimeCandle.time === lastTime) {
                this.binanceData[this.binanceData.length - 1] = {
                    ...lastCandle,
                    ...realtimeCandle
                };
            } else if (realtimeCandle.time > lastTime) {
                this.binanceData.push(realtimeCandle);
            }
        }

        this.candleData = [...this.binanceData];
        this.renderer.drawChart(symbol, this.candleData);
    }
}
