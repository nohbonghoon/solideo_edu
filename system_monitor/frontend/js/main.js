/**
 * 메인 애플리케이션 로직
 */

// 상태 변수
let isMonitoring = false;
let startTime = null;
let timerInterval = null;
let dataPointCount = 0;

// DOM 요소
const btnStart = document.getElementById('btnStart');
const btnStop = document.getElementById('btnStop');
const btnReport = document.getElementById('btnReport');
const elapsedTimeEl = document.getElementById('elapsedTime');
const dataPointsCountEl = document.getElementById('dataPointsCount');

// 이벤트 리스너
document.addEventListener('DOMContentLoaded', () => {
    btnStart.addEventListener('click', handleStart);
    btnStop.addEventListener('click', handleStop);
    btnReport.addEventListener('click', handleGenerateReport);
});

function handleStart() {
    if (startMonitoring()) {
        isMonitoring = true;
        startTime = Date.now();
        dataPointCount = 0;

        btnStart.disabled = true;
        btnStop.disabled = false;
        btnReport.disabled = true;

        resetCharts();
        startTimer();
        showToast('모니터링을 시작합니다', 'success');
    }
}

function handleStop() {
    if (stopMonitoring()) {
        isMonitoring = false;
        stopTimer();

        btnStart.disabled = false;
        btnStop.disabled = true;
        btnReport.disabled = false;

        showToast('모니터링이 중지되었습니다', 'info');
    }
}

async function handleGenerateReport() {
    btnReport.disabled = true;
    btnReport.innerHTML = '<span class="btn-icon">⏳</span> 생성 중...';

    try {
        const response = await fetch('/api/report', { method: 'POST' });
        const result = await response.json();

        if (result.success) {
            showToast('PDF 리포트가 생성되었습니다!', 'success');
            window.open(result.download_url, '_blank');
        } else {
            showToast('리포트 생성 실패: ' + result.error, 'error');
        }
    } catch (error) {
        showToast('리포트 생성 오류: ' + error.message, 'error');
    } finally {
        btnReport.disabled = false;
        btnReport.innerHTML = '<span class="btn-icon">📄</span> PDF 리포트 생성';
    }
}

function startTimer() {
    timerInterval = setInterval(() => {
        const elapsed = Math.floor((Date.now() - startTime) / 1000);
        const minutes = Math.floor(elapsed / 60);
        const seconds = elapsed % 60;
        elapsedTimeEl.textContent =
            String(minutes).padStart(2, '0') + ':' + String(seconds).padStart(2, '0');

        // 5분 자동 중지
        if (elapsed >= 300) {
            handleStop();
            showToast('5분 모니터링이 완료되었습니다!', 'success');
        }
    }, 1000);
}

function stopTimer() {
    if (timerInterval) {
        clearInterval(timerInterval);
        timerInterval = null;
    }
}

function handleSystemData(data) {
    if (!isMonitoring) return;

    dataPointCount++;
    dataPointsCountEl.textContent = dataPointCount;

    updateCPU(data.cpu);
    updateGPU(data.gpu);
    updateMemory(data.memory);
    updateNetwork(data.network);
    updateDisk(data.disk);
    updateProcesses(data.processes);
    updateCharts(data);
}

function handleMonitoringStatus(data) {
    isMonitoring = data.active;
}

function updateCPU(cpu) {
    if (!cpu) return;

    document.getElementById('cpuPercent').textContent = cpu.percent + '%';
    document.getElementById('cpuCores').textContent =
        (cpu.cores?.physical || '-') + ' / ' + (cpu.cores?.logical || '-');
    document.getElementById('cpuFreq').textContent = (cpu.frequency?.current || '-') + ' MHz';
    document.getElementById('cpuTemp').textContent = cpu.temperature ? cpu.temperature + '°C' : 'N/A';

    const gauge = document.getElementById('cpuGauge');
    const offset = 283 - (283 * cpu.percent / 100);
    gauge.style.strokeDashoffset = offset;
}

function updateGPU(gpu) {
    if (!gpu?.available || !gpu.gpus?.length) {
        document.getElementById('gpuPercent').textContent = 'N/A';
        return;
    }

    const g = gpu.gpus[0];
    document.getElementById('gpuPercent').textContent = g.percent + '%';
    document.getElementById('gpuVram').textContent =
        g.memory?.used?.toFixed(1) + ' / ' + g.memory?.total?.toFixed(1) + ' GB';
    document.getElementById('gpuTemp').textContent = g.temperature ? g.temperature + '°C' : 'N/A';
    document.getElementById('gpuPower').textContent = g.power?.current ? g.power.current + ' W' : 'N/A';

    const gauge = document.getElementById('gpuGauge');
    const offset = 283 - (283 * g.percent / 100);
    gauge.style.strokeDashoffset = offset;
}

function updateMemory(memory) {
    if (!memory?.virtual) return;

    const v = memory.virtual;
    document.getElementById('memoryUsed').textContent = v.used.toFixed(1);
    document.getElementById('memoryTotal').textContent = v.total.toFixed(1);
    document.getElementById('memoryPercent').textContent = '(' + v.percent + '%)';
    document.getElementById('memoryAvailable').textContent = v.available.toFixed(1) + ' GB';
    document.getElementById('memorySwap').textContent = (memory.swap?.used || 0).toFixed(1) + ' GB';
    document.getElementById('memoryBar').style.width = v.percent + '%';
}

function updateNetwork(network) {
    if (!network?.io) return;

    const io = network.io;
    document.getElementById('uploadSpeed').textContent = io.upload_speed.toFixed(2);
    document.getElementById('downloadSpeed').textContent = io.download_speed.toFixed(2);
    document.getElementById('totalSent').textContent = io.total_sent_gb.toFixed(2) + ' GB';
    document.getElementById('totalReceived').textContent = io.total_recv_gb.toFixed(2) + ' GB';
}

function updateDisk(disk) {
    if (!disk?.partitions) return;

    const container = document.getElementById('diskGrid');
    container.innerHTML = '';

    disk.partitions.forEach(p => {
        const barClass = p.percent > 90 ? 'danger' : p.percent > 70 ? 'warning' : '';

        const item = document.createElement('div');
        item.className = 'disk-item';

        const header = document.createElement('div');
        header.className = 'disk-header';

        const nameSpan = document.createElement('span');
        nameSpan.className = 'disk-name';
        nameSpan.textContent = p.device;

        const percentSpan = document.createElement('span');
        percentSpan.className = 'disk-percent';
        percentSpan.textContent = p.percent + '%';

        header.appendChild(nameSpan);
        header.appendChild(percentSpan);

        const bar = document.createElement('div');
        bar.className = 'disk-bar';

        const barFill = document.createElement('div');
        barFill.className = 'disk-bar-fill ' + barClass;
        barFill.style.width = p.percent + '%';

        bar.appendChild(barFill);

        const info = document.createElement('div');
        info.className = 'disk-info';
        info.textContent = p.used + ' / ' + p.total + ' GB';

        item.appendChild(header);
        item.appendChild(bar);
        item.appendChild(info);

        container.appendChild(item);
    });
}

function updateProcesses(processes) {
    if (!processes) return;

    const cpuTable = document.querySelector('#cpuProcessTable tbody');
    const memTable = document.querySelector('#memoryProcessTable tbody');

    // CPU 프로세스 업데이트
    cpuTable.innerHTML = '';
    (processes.top_cpu || []).slice(0, 5).forEach(p => {
        const row = document.createElement('tr');

        const nameCell = row.insertCell();
        nameCell.textContent = (p.name || 'N/A').substring(0, 25);

        const pidCell = row.insertCell();
        pidCell.textContent = p.pid;

        const percentCell = row.insertCell();
        percentCell.textContent = p.cpu_percent + '%';

        cpuTable.appendChild(row);
    });

    // 메모리 프로세스 업데이트
    memTable.innerHTML = '';
    (processes.top_memory || []).slice(0, 5).forEach(p => {
        const row = document.createElement('tr');

        const nameCell = row.insertCell();
        nameCell.textContent = (p.name || 'N/A').substring(0, 25);

        const pidCell = row.insertCell();
        pidCell.textContent = p.pid;

        const percentCell = row.insertCell();
        percentCell.textContent = (p.memory_percent || 0).toFixed(1) + '%';

        memTable.appendChild(row);
    });
}

function showToast(message, type = 'info') {
    const container = document.getElementById('toastContainer');
    const icons = { success: '✅', error: '❌', warning: '⚠️', info: 'ℹ️' };

    const toast = document.createElement('div');
    toast.className = 'toast ' + type;

    const iconSpan = document.createElement('span');
    iconSpan.className = 'toast-icon';
    iconSpan.textContent = icons[type] || 'ℹ️';

    const messageSpan = document.createElement('span');
    messageSpan.className = 'toast-message';
    messageSpan.textContent = message;

    toast.appendChild(iconSpan);
    toast.appendChild(messageSpan);

    container.appendChild(toast);
    setTimeout(() => toast.remove(), 4000);
}
