/**
 * Chart.js 설정 및 관리
 */

// 차트 인스턴스
let mainChart = null;
let networkChart = null;

// 차트 데이터 저장
const chartData = {
    labels: [],
    cpu: [],
    gpu: [],
    memory: [],
    upload: [],
    download: [],
    maxPoints: 60 // 최근 60개 데이터 포인트 (1분)
};

// 색상 정의
const chartColors = {
    cpu: {
        border: '#10b981',
        background: 'rgba(16, 185, 129, 0.1)'
    },
    gpu: {
        border: '#8b5cf6',
        background: 'rgba(139, 92, 246, 0.1)'
    },
    memory: {
        border: '#f59e0b',
        background: 'rgba(245, 158, 11, 0.1)'
    },
    upload: {
        border: '#10b981',
        background: 'rgba(16, 185, 129, 0.2)'
    },
    download: {
        border: '#06b6d4',
        background: 'rgba(6, 182, 212, 0.2)'
    }
};

// 공통 차트 옵션
const commonOptions = {
    responsive: true,
    maintainAspectRatio: false,
    animation: {
        duration: 300
    },
    interaction: {
        intersect: false,
        mode: 'index'
    },
    plugins: {
        legend: {
            display: false
        },
        tooltip: {
            backgroundColor: 'rgba(30, 41, 59, 0.95)',
            titleColor: '#f8fafc',
            bodyColor: '#94a3b8',
            borderColor: 'rgba(255, 255, 255, 0.1)',
            borderWidth: 1,
            padding: 12,
            cornerRadius: 8,
            titleFont: {
                size: 13,
                weight: '600'
            },
            bodyFont: {
                size: 12
            }
        }
    },
    scales: {
        x: {
            grid: {
                color: 'rgba(255, 255, 255, 0.05)',
                drawBorder: false
            },
            ticks: {
                color: '#64748b',
                font: {
                    size: 10
                },
                maxRotation: 0
            }
        },
        y: {
            min: 0,
            max: 100,
            grid: {
                color: 'rgba(255, 255, 255, 0.05)',
                drawBorder: false
            },
            ticks: {
                color: '#64748b',
                font: {
                    size: 10
                },
                callback: function (value) {
                    return value + '%';
                }
            }
        }
    }
};

/**
 * 메인 차트 초기화
 */
function initMainChart() {
    const ctx = document.getElementById('mainChart');
    if (!ctx) return;

    mainChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [
                {
                    label: 'CPU',
                    data: [],
                    borderColor: chartColors.cpu.border,
                    backgroundColor: chartColors.cpu.background,
                    borderWidth: 2,
                    fill: true,
                    tension: 0.4,
                    pointRadius: 0,
                    pointHoverRadius: 4
                },
                {
                    label: 'GPU',
                    data: [],
                    borderColor: chartColors.gpu.border,
                    backgroundColor: chartColors.gpu.background,
                    borderWidth: 2,
                    fill: true,
                    tension: 0.4,
                    pointRadius: 0,
                    pointHoverRadius: 4
                },
                {
                    label: '메모리',
                    data: [],
                    borderColor: chartColors.memory.border,
                    backgroundColor: chartColors.memory.background,
                    borderWidth: 2,
                    fill: true,
                    tension: 0.4,
                    pointRadius: 0,
                    pointHoverRadius: 4
                }
            ]
        },
        options: {
            ...commonOptions,
            plugins: {
                ...commonOptions.plugins,
                tooltip: {
                    ...commonOptions.plugins.tooltip,
                    callbacks: {
                        label: function (context) {
                            return context.dataset.label + ': ' + context.parsed.y.toFixed(1) + '%';
                        }
                    }
                }
            }
        }
    });
}

/**
 * 네트워크 차트 초기화
 */
function initNetworkChart() {
    const ctx = document.getElementById('networkChart');
    if (!ctx) return;

    networkChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [
                {
                    label: '업로드',
                    data: [],
                    borderColor: chartColors.upload.border,
                    backgroundColor: chartColors.upload.background,
                    borderWidth: 2,
                    fill: true,
                    tension: 0.4,
                    pointRadius: 0,
                    pointHoverRadius: 4
                },
                {
                    label: '다운로드',
                    data: [],
                    borderColor: chartColors.download.border,
                    backgroundColor: chartColors.download.background,
                    borderWidth: 2,
                    fill: true,
                    tension: 0.4,
                    pointRadius: 0,
                    pointHoverRadius: 4
                }
            ]
        },
        options: {
            ...commonOptions,
            scales: {
                ...commonOptions.scales,
                y: {
                    ...commonOptions.scales.y,
                    min: 0,
                    max: undefined,
                    suggestedMax: 10,
                    ticks: {
                        color: '#64748b',
                        font: {
                            size: 10
                        },
                        callback: function (value) {
                            return value.toFixed(1) + ' MB/s';
                        }
                    }
                }
            },
            plugins: {
                ...commonOptions.plugins,
                tooltip: {
                    ...commonOptions.plugins.tooltip,
                    callbacks: {
                        label: function (context) {
                            return context.dataset.label + ': ' + context.parsed.y.toFixed(2) + ' MB/s';
                        }
                    }
                }
            }
        }
    });
}

/**
 * 차트 데이터 업데이트
 */
function updateCharts(data) {
    const now = new Date();
    const timeLabel = now.toLocaleTimeString('ko-KR', { hour: '2-digit', minute: '2-digit', second: '2-digit' });

    // 데이터 추가
    chartData.labels.push(timeLabel);
    chartData.cpu.push(data.cpu?.percent || 0);

    // GPU 데이터 처리
    let gpuPercent = 0;
    if (data.gpu?.available && data.gpu?.gpus?.length > 0) {
        gpuPercent = data.gpu.gpus[0].percent || 0;
    }
    chartData.gpu.push(gpuPercent);

    chartData.memory.push(data.memory?.virtual?.percent || 0);
    chartData.upload.push(data.network?.io?.upload_speed || 0);
    chartData.download.push(data.network?.io?.download_speed || 0);

    // 최대 데이터 포인트 유지
    if (chartData.labels.length > chartData.maxPoints) {
        chartData.labels.shift();
        chartData.cpu.shift();
        chartData.gpu.shift();
        chartData.memory.shift();
        chartData.upload.shift();
        chartData.download.shift();
    }

    // 메인 차트 업데이트
    if (mainChart) {
        mainChart.data.labels = [...chartData.labels];
        mainChart.data.datasets[0].data = [...chartData.cpu];
        mainChart.data.datasets[1].data = [...chartData.gpu];
        mainChart.data.datasets[2].data = [...chartData.memory];
        mainChart.update('none');
    }

    // 네트워크 차트 업데이트
    if (networkChart) {
        networkChart.data.labels = [...chartData.labels];
        networkChart.data.datasets[0].data = [...chartData.upload];
        networkChart.data.datasets[1].data = [...chartData.download];

        // Y축 최대값 동적 조정
        const maxSpeed = Math.max(...chartData.upload, ...chartData.download, 1);
        networkChart.options.scales.y.suggestedMax = Math.ceil(maxSpeed * 1.2);

        networkChart.update('none');
    }
}

/**
 * 차트 초기화
 */
function resetCharts() {
    chartData.labels = [];
    chartData.cpu = [];
    chartData.gpu = [];
    chartData.memory = [];
    chartData.upload = [];
    chartData.download = [];

    if (mainChart) {
        mainChart.data.labels = [];
        mainChart.data.datasets.forEach(dataset => {
            dataset.data = [];
        });
        mainChart.update();
    }

    if (networkChart) {
        networkChart.data.labels = [];
        networkChart.data.datasets.forEach(dataset => {
            dataset.data = [];
        });
        networkChart.update();
    }
}

// 차트 초기화 실행
document.addEventListener('DOMContentLoaded', () => {
    initMainChart();
    initNetworkChart();
});
