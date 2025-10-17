// ma_utils.js
export const maConfig = {
    7: { window: 2, alert: true },
    25: { window: 7, alert: true },
    99: { window: 15, alert: false }
};

export const maPeriods = Object.keys(maConfig).map(Number);

export class MovingAverageUtils {
    constructor() { }

    calculateSMA(data, period) {
        const closes = data.map(d => d.close);
        const sma = [];

        for (let i = 0; i < closes.length; i++) {
            if (i < period - 1) {
                sma.push(null);
            } else {
                const slice = closes.slice(i - period + 1, i + 1);
                const avg = slice.reduce((sum, val) => sum + val, 0) / period;
                sma.push(avg);
            }
        }

        return sma;
    }

    calculateEMA(data, period) {
        const closes = data.map(d => d.close);
        const ema = [];
        const multiplier = 2 / (period + 1);
        let prevEma = closes[0];

        closes.forEach((price, i) => {
            if (i === 0) {
                ema.push(price);
            } else {
                const nextEma = price * multiplier + prevEma * (1 - multiplier);
                ema.push(nextEma);
                prevEma = nextEma;
            }
        });

        return ema;
    }

    generateMATraces(data, periods, times) {
        const colors = ['orange', 'blue', 'purple', 'teal', 'brown'];

        return periods.map((period, index) => {
            const ma = this.calculateSMA(data, period);
            return {
                x: times,
                y: ma,
                type: 'scatter',
                mode: 'lines',
                line: {
                    color: colors[index % colors.length],
                    width: 2
                },
                name: `MA${period}`
            };
        });
    }
    /**
     * Tìm các điểm local extrema (max hoặc min) trên MA.
     * @param {Array} maValues - Mảng giá trị MA.
     * @param {Number} windowSize - Số điểm so sánh trước và sau.
     * @returns {Array} - Danh sách các điểm cực trị, mỗi phần tử là: { index, type: 'max' | 'min' }
     */
    findLocalExtrema(maValues, windowSize, times) {
        const extrema = [];
        const leftWindow = windowSize;
        const rightWindow = Math.floor(windowSize / 2);

        for (let i = leftWindow; i < maValues.length - rightWindow; i++) {
            const currentValue = maValues[i];
            if (currentValue === null) continue;

            const prevPoints = maValues.slice(i - leftWindow, i);
            const nextPoints = maValues.slice(i + 1, i + 1 + rightWindow);

            if (prevPoints.includes(null) || nextPoints.includes(null)) continue;

            const isLocalMax = prevPoints.every(v => currentValue > v) && nextPoints.every(v => currentValue > v);
            const isLocalMin = prevPoints.every(v => currentValue < v) && nextPoints.every(v => currentValue < v);

            if (isLocalMax || isLocalMin) {
                const type = isLocalMax ? 'max' : 'min';

                // Giá vào lệnh là tại nến rightWindow sau local extrema
                const entryIndex = i + rightWindow;
                const entryPrice = maValues[entryIndex] ?? null;

                // Cắt lỗ = chính là giá trị tại điểm cực trị
                const stopLossPrice = currentValue;

                // Tìm đối lập trước đó để làm chốt lời
                let takeProfitPrice = null;
                for (let j = extrema.length - 1; j >= 0; j--) {
                    const prev = extrema[j];
                    if (prev.type !== type) {
                        takeProfitPrice = maValues[prev.index];
                        break;
                    }
                }

                extrema.push({
                    index: i,
                    time: times[i],
                    type,
                    entryPrice,
                    stopLossPrice,
                    takeProfitPrice
                });
            }
        }

        return extrema;
    }
}
