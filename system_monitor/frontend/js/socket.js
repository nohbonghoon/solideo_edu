/**
 * Socket.IO 연결 관리
 */
let socket = null;
let isConnected = false;

function initSocket() {
    socket = io(window.location.origin, {
        reconnection: true,
        reconnectionAttempts: 10,
        reconnectionDelay: 1000
    });

    socket.on('connect', () => {
        isConnected = true;
        updateConnectionStatus('connected');
    });

    socket.on('disconnect', () => {
        isConnected = false;
        updateConnectionStatus('disconnected');
    });

    socket.on('system_data', handleSystemData);
    socket.on('monitoring_status', handleMonitoringStatus);
}

function updateConnectionStatus(status) {
    const el = document.getElementById('connectionStatus');
    const text = el.querySelector('.status-text');
    el.classList.remove('connected', 'disconnected');
    el.classList.add(status);
    text.textContent = status === 'connected' ? '연결됨' : '연결 끊김';
}

function startMonitoring() {
    if (socket && isConnected) {
        socket.emit('start_monitoring');
        return true;
    }
    return false;
}

function stopMonitoring() {
    if (socket && isConnected) {
        socket.emit('stop_monitoring');
        return true;
    }
    return false;
}

document.addEventListener('DOMContentLoaded', initSocket);
