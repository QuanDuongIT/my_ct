async function fetchData() {
    const symbolSelect = document.getElementById("symbol-select");
    const symbol = symbolSelect.value;

    const response = await fetch(`/prices?symbol=${symbol}`);
    const data = await response.json();

    // Dữ liệu trả về là { symbol: [...] }
    // Lấy dữ liệu mảng price từ key tương ứng
    const prices = data[symbol];
    if (!prices || prices.length === 0) {
        console.warn("No data for symbol", symbol);
        return;
    }

    const times = prices.map(d => d.time);
    const opens = prices.map(d => d.open);
    const highs = prices.map(d => d.high);
    const lows = prices.map(d => d.low);
    const closes = prices.map(d => d.close);

    // Giá mới nhất
    const latestPrice = closes[closes.length - 1];
    const priceEl = document.getElementById("current-price");
    const previousPrice = priceEl.dataset.prevPrice || latestPrice;
    priceEl.innerText = latestPrice.toLocaleString();
    priceEl.dataset.prevPrice = latestPrice;

    if (latestPrice > previousPrice) {
        priceEl.style.color = "green";
    } else if (latestPrice < previousPrice) {
        priceEl.style.color = "red";
    } else {
        priceEl.style.color = "black";
    }

    const trace = {
        x: times,
        open: opens,
        high: highs,
        low: lows,
        close: closes,
        type: 'candlestick',
        increasing: { line: { color: 'green' } },
        decreasing: { line: { color: 'red' } }
    };

    const layout = {
        title: `${symbol.toUpperCase()} Candlestick Chart (1m)`,
        xaxis: { title: 'Time' },
        yaxis: { title: 'Price (USD)' }
    };

    Plotly.newPlot('chart', [trace], layout);
}

// Gọi lại fetchData khi đổi symbol
document.getElementById("symbol-select").addEventListener("change", fetchData);

// Update dữ liệu mỗi 5 giây thay vì 0.1s (100ms quá nhanh và tốn tài nguyên)
setInterval(fetchData, 100);
fetchData();
