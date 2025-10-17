import { ChartRenderer } from "./chart_manager.js";
import { ChartDataManager } from "./data_fetcher.js";

const chartDiv = document.getElementById('chart');
const audio = document.getElementById("alert-sound");
function unlockAudio() {
    audio.play().then(() => {
        audio.pause();
        audio.currentTime = 0;
        chartDiv.removeEventListener('click', unlockAudio);
        alert("Âm thanh đã được mở (audio unlocked)!");
    }).catch(err => {
        console.warn("Cannot unlock audio yet:", err);
    });
}

const symbolSelect = document.getElementById("symbol-select");
// Khởi tạo class và bắt đầu
const renderer = new ChartRenderer();
const dataManager = new ChartDataManager(renderer);

chartDiv.addEventListener('wheel', (e) => renderer.handleWheel(e), { passive: false });

chartDiv.addEventListener('click', unlockAudio);

// Khi đổi symbol
symbolSelect.addEventListener("change", () => {
    const newSymbol = symbolSelect.value;

    // Cập nhật tiêu đề
    const titleElement = document.querySelector(".info-panel h2");
    if (titleElement) {
        titleElement.textContent = `Biểu đồ nến ${newSymbol.toUpperCase()}`;
    }

    // Load lại biểu đồ
    dataManager.loadInitialChart(newSymbol);
});
// Load ban đầu
const initialSymbol = symbolSelect.value;
dataManager.loadInitialChart(initialSymbol);

// Realtime mỗi 500ms
setInterval(() => {
    const symbol = symbolSelect.value;
    dataManager.fetchRealtimeData(symbol);
}, 500);

const chartContainer = document.getElementById('chart-container');
const resizeHandle = document.querySelector('.resize-handle');

let isResizing = false;
let startX, startY, startWidth, startHeight;

resizeHandle.addEventListener('mousedown', (e) => {
    e.preventDefault();
    isResizing = true;
    startX = e.clientX;
    startY = e.clientY;
    startWidth = chartContainer.offsetWidth;
    startHeight = chartContainer.offsetHeight;

    document.addEventListener('mousemove', handleResize);
    document.addEventListener('mouseup', stopResize);
});

function handleResize(e) {
    if (!isResizing) return;

    let newWidth = startWidth + (e.clientX - startX);
    let newHeight = startHeight + (e.clientY - startY);

    // Giới hạn kích thước tối thiểu
    newWidth = Math.max(300, newWidth);
    newHeight = Math.max(200, newHeight);

    chartContainer.style.width = newWidth + 'px';
    chartContainer.style.height = newHeight + 'px';

    Plotly.Plots.resize(chartDiv); // cập nhật biểu đồ
}

function stopResize() {
    isResizing = false;
    document.removeEventListener('mousemove', handleResize);
    document.removeEventListener('mouseup', stopResize);
}

