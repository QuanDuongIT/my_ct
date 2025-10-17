import { MovingAverageUtils, maConfig, maPeriods } from "./ma_utils.js";

export const MAX_CANDLES = 800;
const priceEl = document.getElementById("current-price");
export const alertCandleLookback = 5;

export class ChartRenderer {
    constructor() {
        this.yRange = null;
        this.yRange2 = null;
        this.visibleCandles = 60;
        this.xRange = null;
        // 👇 Thêm instance MA utils
        this.maUtils = new MovingAverageUtils();

        // Giữ lại symbol/data hiện tại để redraw
        this.currentSymbol = null;
        this.currentCandleData = null;
        this.prevMAExtremes = new Set();

    }

    drawChart(symbol, candleData) {
        let combined = [...candleData];
        if (combined.length > MAX_CANDLES) {
            combined = combined.slice(combined.length - MAX_CANDLES);
        }
        const times = combined.map(d => d.time);
        const opens = combined.map(d => d.open);
        const highs = combined.map(d => d.high);
        const lows = combined.map(d => d.low);
        const closes = combined.map(d => d.close);
        const volumes = combined.map(d => d.volume || 0);

        const visibleCandles = this.visibleCandles;
        const startIdx = Math.max(combined.length - visibleCandles, 0);
        const xStart = new Date(times[startIdx]).getTime();
        const xEnd = new Date(times[times.length - 1]).getTime();


        const candleTrace = {
            x: times,
            open: opens,
            high: highs,
            low: lows,
            close: closes,
            type: 'candlestick',
            increasing: { line: { color: 'green' } },
            decreasing: { line: { color: 'red' } },
            xaxis: 'x',
            yaxis: 'y1',
            name: 'Price'
        };

        const volumeTrace = {
            x: times,
            y: volumes,
            type: 'bar',
            marker: {
                color: volumes.map((v, i) => (closes[i] > opens[i] ? 'green' : 'red'))
            },
            xaxis: 'x',
            yaxis: 'y2',
            name: 'Volume'
        };

        const timesTimestamp = times.map(t => new Date(t).getTime());
        const minTime = Math.min(...timesTimestamp);
        const maxTime = Math.max(...timesTimestamp);
        const fullRange = maxTime - minTime;
        const extendedMax = maxTime + 0.2 * fullRange;

        if (!this.yRange) {
            const xMin = this.xRange ? new Date(this.xRange[0]).getTime() : xStart;
            const xMax = this.xRange ? new Date(this.xRange[1]).getTime() : xEnd;

            // Lấy các chỉ số nến trong khoảng xRange
            const visibleIndexes = times
                .map((t, i) => ({ t: new Date(t).getTime(), i }))
                .filter(d => d.t >= xMin && d.t <= xMax)
                .map(d => d.i);

            if (visibleIndexes.length > 0) {
                const visibleHighs = visibleIndexes.map(i => highs[i]);
                const visibleLows = visibleIndexes.map(i => lows[i]);

                const minPrice = Math.min(...visibleLows);
                const maxPrice = Math.max(...visibleHighs);
                const paddingRatio = 0.05;
                const range = maxPrice - minPrice;

                this.yRange = [
                    minPrice - range * paddingRatio,
                    maxPrice + range * paddingRatio
                ];
            } else {
                // fallback nếu không có dữ liệu
                const minPrice = Math.min(...lows);
                const maxPrice = Math.max(...highs);
                this.yRange = [minPrice, maxPrice];
            }
        }
        if (!this.yRange2) {
            const minVol = 0;
            const maxVol = Math.max(...volumes);
            this.yRange2 = [minVol, maxVol];
        }

        const maAnnotations = [];
        // ... trong drawChart ...

        const maTraces = this.maUtils.generateMATraces(combined, maPeriods, times);

        maPeriods.forEach(period => {
            const maValues = this.maUtils.calculateSMA(combined, period);
            const { window: windowSize, alert: isAlertEnabled } = maConfig[period];

            const extremaPoints = this.maUtils.findLocalExtrema(maValues, windowSize, times);

            extremaPoints.forEach(extrema => {
                const i = extrema.index;
                const isLocalMax = extrema.type === 'max';
                const triangleSymbol = isLocalMax ? '▼' : '▲';
                const annotationColor = isLocalMax ? 'red' : 'green';
                const yPos = isLocalMax ? highs[i] : lows[i];
                const key = `${period}_${i}`;

                const isRecent = i >= combined.length - alertCandleLookback;

                if (!this.prevMAExtremes.has(key) && isAlertEnabled && isRecent) {
                    console.log("isRecent: ", extrema);
                    const audio = document.getElementById("alert-sound");
                    if (audio) {
                        audio.play().catch(err => console.warn("Cannot play sound:", err));
                    }
                }

                this.prevMAExtremes.add(key);

                maAnnotations.push({
                    x: extrema.time,
                    y: yPos,
                    xref: 'x',
                    yref: 'y1',
                    text: triangleSymbol,
                    showarrow: false,
                    font: {
                        color: annotationColor,
                        size: 18
                    },
                    yshift: isLocalMax ? 10 : -10,
                    bgcolor: 'rgba(255,255,255,0.8)',
                    borderpad: 2,
                    align: 'center'
                });
            });
        });

        const lastClose = closes[closes.length - 1];
        // console.log('MA annotations:', maAnnotations);

        const layout = {
            title: symbol.toUpperCase() + ' Candlestick Chart with Volume',
            grid: { rows: 2, columns: 1, roworder: 'top to bottom', subplots: [['xy'], ['xy2']] },
            xaxis: {
                title: 'Time',
                rangeslider: { visible: false },
                range: this.xRange || [xStart, xEnd],
                type: 'date'
            },
            yaxis: {
                title: 'Price',
                domain: [0.3, 1],
                side: 'right',
                range: this.yRange
            },
            yaxis2: {
                title: 'Volume',
                domain: [0, 0.25],
                side: 'right',
                range: this.yRange2
            },
            legend: { orientation: 'h' },
            margin: { t: 40, b: 40 },
            dragmode: 'pan',
            shapes: [
                {
                    type: 'line',
                    x0: minTime,
                    x1: extendedMax,
                    y0: lastClose,
                    y1: lastClose,
                    xref: 'x',
                    yref: 'y1',
                    line: {
                        color: 'blue',
                        width: 1,
                        dash: 'dash'
                    }
                }
            ],
            annotations: [
                {
                    x: 1, // sát mép phải
                    y: lastClose,
                    xref: 'paper', // vị trí x theo khung hình
                    yref: 'y1',    // giữ theo giá trục Y
                    text: lastClose.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 }),
                    showarrow: false,
                    font: { color: 'blue', size: 12, family: 'Arial, sans-serif' },
                    xanchor: 'left',  // bắt đầu từ mép phải và đẩy ra ngoài
                    yanchor: 'middle',
                    xshift: 6, // dịch vào 1 chút để khỏi dính viền
                    bgcolor: 'rgba(255, 255, 255, 0.7)',
                    borderpad: 2,
                    bordercolor: 'blue',
                    borderwidth: 1,
                    align: 'center'
                },
                ...maAnnotations
            ]
        };

        // Vẽ biểu đồ với candle + volume + MA
        Plotly.react('chart', [candleTrace, volumeTrace, ...maTraces], layout);

        // Gắn sự kiện để theo dõi khi người dùng kéo hoặc zoom trục X
        const chartEl = document.getElementById('chart');
        chartEl.on('plotly_relayout', (eventData) => {
            if (eventData['xaxis.range[0]'] && eventData['xaxis.range[1]']) {
                this.xRange = [eventData['xaxis.range[0]'], eventData['xaxis.range[1]']];
                this.yRange = null; // ← Reset y để vẽ lại theo vùng X mới
                this.drawChart(this.currentSymbol, this.currentCandleData);
            }
        });

        const latestPrice = closes[closes.length - 1];
        const previousPrice = parseFloat(priceEl.dataset.prevPrice || latestPrice);
        priceEl.innerText = latestPrice.toLocaleString();
        priceEl.dataset.prevPrice = latestPrice;

        if (latestPrice > previousPrice) {
            priceEl.style.color = "green";
        } else if (latestPrice < previousPrice) {
            priceEl.style.color = "red";
        } else {
            priceEl.style.color = "black";
        }
    }

    zoomYAxis(deltaY, yRangeVar, axisName) {
        const zoomFactor = 0.1;
        let [min, max] = yRangeVar;
        const range = max - min;
        const center = (max + min) / 2;
        const zoomAmount = range * zoomFactor * (deltaY > 0 ? 1 : -1);
        let newRange = range + zoomAmount;
        const minRange = 0.01 * range;
        if (newRange < minRange) newRange = minRange;
        const newMin = center - newRange / 2;
        const newMax = center + newRange / 2;
        yRangeVar[0] = newMin;
        yRangeVar[1] = newMax;

        Plotly.relayout('chart', {
            [axisName + '.range']: [newMin, newMax]
        });
    }

    handleWheel(event) {
        event.preventDefault();

        const rect = event.currentTarget.getBoundingClientRect();
        const x = event.clientX - rect.left;
        const y = event.clientY - rect.top;
        const width = rect.width;
        const height = rect.height;

        const rightThreshold = 100;
        const isNearYAxis = x >= width - rightThreshold;

        if (event.ctrlKey && !isNearYAxis) {
            // 👇 Ctrl + Scroll bên trái = zoom trục X (số nến hiển thị)
            const zoomFactor = 5;
            if (event.deltaY < 0) {
                // Zoom in (ít nến hơn)
                this.visibleCandles = Math.max(10, this.visibleCandles - zoomFactor);
            } else {
                // Zoom out (nhiều nến hơn, tối đa MAX_CANDLES)
                this.visibleCandles = Math.min(MAX_CANDLES, this.visibleCandles + zoomFactor);
            }
            this.drawChart(this.currentSymbol, this.currentCandleData); // 👈 Gọi lại biểu đồ
            return;
        }

        if (!isNearYAxis) return;

        const volumeHeight = height * 0.6;
        const priceHeight = height * 0.3;

        if (y >= height - priceHeight) {
            this.zoomYAxis(event.deltaY, this.yRange2, 'yaxis2');
        } else if (y <= volumeHeight) {
            this.zoomYAxis(event.deltaY, this.yRange, 'yaxis');
        }
    }


    resetZoom() {
        this.yRange = null;
        this.yRange2 = null;
        this.prevMAExtremes = new Set();
    }
}
