"""
시스템 리소스 실시간 모니터링 서버
Flask + Socket.IO 기반 웹 서버
"""
import os
import json
import time
import threading
import logging
from datetime import datetime
from collections import deque

from flask import Flask, render_template, send_from_directory, jsonify, request
from flask_socketio import SocketIO, emit
from flask_cors import CORS

# 로깅 설정
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

from collectors import (
    CPUCollector, 
    GPUCollector, 
    MemoryCollector, 
    DiskCollector, 
    NetworkCollector,
    ProcessCollector
)
from report import PDFReportGenerator

# Flask 앱 설정
app = Flask(__name__,
            static_folder='../frontend',
            template_folder='../frontend')

# SECRET_KEY는 환경 변수에서 가져오거나 무작위 생성
secret_key = os.getenv('SECRET_KEY')
if not secret_key:
    secret_key = os.urandom(24).hex()
app.config['SECRET_KEY'] = secret_key

CORS(app)

# Socket.IO 설정
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

# 데이터 수집기 초기화
cpu_collector = CPUCollector()
gpu_collector = GPUCollector()
memory_collector = MemoryCollector()
disk_collector = DiskCollector()
network_collector = NetworkCollector()
process_collector = ProcessCollector()
pdf_generator = PDFReportGenerator()

# 모니터링 상태
monitoring_active = False
monitoring_thread = None
monitor_lock = threading.Lock()
monitoring_data = {
    'history': deque(maxlen=300),  # 5분간 1초마다 = 300개
    'start_time': None,
    'latest': None
}

def collect_all_data() -> dict:
    """모든 시스템 데이터 수집"""
    return {
        'timestamp': datetime.now().isoformat(),
        'cpu': cpu_collector.collect(),
        'gpu': gpu_collector.collect(),
        'memory': memory_collector.collect(),
        'disk': disk_collector.collect(),
        'network': network_collector.collect(),
        'processes': process_collector.collect()
    }

def monitoring_loop():
    """모니터링 루프 - 백그라운드 스레드에서 실행"""
    global monitoring_active, monitoring_data

    while monitoring_active:
        try:
            data = collect_all_data()

            with monitor_lock:
                monitoring_data['latest'] = data
                monitoring_data['history'].append(data)

            # 경과 시간 계산
            if monitoring_data['start_time']:
                elapsed = (datetime.now() - monitoring_data['start_time']).total_seconds()
                data['elapsed_seconds'] = elapsed

            # 클라이언트에 데이터 전송
            socketio.emit('system_data', data, broadcast=True)

            time.sleep(1)  # 1초마다 업데이트

        except Exception as e:
            logger.error(f"Monitoring error: {e}", exc_info=True)
            time.sleep(1)

# ==================== Routes ====================

@app.route('/')
def index():
    """메인 대시보드 페이지"""
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/css/<path:filename>')
def serve_css(filename):
    """CSS 파일 서빙"""
    return send_from_directory(os.path.join(app.static_folder, 'css'), filename)

@app.route('/js/<path:filename>')
def serve_js(filename):
    """JS 파일 서빙"""
    return send_from_directory(os.path.join(app.static_folder, 'js'), filename)

@app.route('/api/status')
def api_status():
    """서버 상태 API"""
    return jsonify({
        'status': 'running',
        'monitoring_active': monitoring_active,
        'data_points': len(monitoring_data['history']),
        'start_time': monitoring_data['start_time'].isoformat() if monitoring_data['start_time'] else None
    })

@app.route('/api/data')
def api_data():
    """현재 시스템 데이터 반환"""
    return jsonify(collect_all_data())

@app.route('/api/history')
def api_history():
    """수집된 히스토리 데이터 반환"""
    with monitor_lock:
        history_list = list(monitoring_data['history'])
    return jsonify({
        'history': history_list,
        'count': len(history_list)
    })

@app.route('/api/report', methods=['POST'])
def api_generate_report():
    """PDF 리포트 생성"""
    try:
        with monitor_lock:
            history_list = list(monitoring_data['history'])
            latest = monitoring_data['latest']

        report_data = {
            'history': history_list,
            'latest': latest,
            'gpu': latest.get('gpu', {}) if latest else {}
        }

        filepath = pdf_generator.generate_report(report_data)
        filename = os.path.basename(filepath)

        return jsonify({
            'success': True,
            'filename': filename,
            'filepath': filepath,
            'download_url': f'/api/report/download/{filename}'
        })
    except Exception as e:
        logger.error(f"Report generation error: {e}", exc_info=True)
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/report/download/<filename>')
def download_report(filename):
    """PDF 리포트 다운로드"""
    reports_dir = os.path.abspath(os.path.join(os.getcwd(), 'reports'))

    # Path Traversal 공격 방어: 절대 경로로 정규화하고 범위 확인
    filepath = os.path.abspath(os.path.join(reports_dir, filename))

    # filepath가 reports_dir 내부에 있는지 확인
    if not filepath.startswith(reports_dir) or not os.path.isfile(filepath):
        logger.warning(f"Attempted unauthorized file access: {filename}")
        return jsonify({'error': 'Access denied'}), 403

    return send_from_directory(reports_dir, filename, as_attachment=True)

# ==================== Socket.IO Events ====================

@socketio.on('connect')
def handle_connect():
    """클라이언트 연결"""
    logger.info('Client connected')
    emit('connection_status', {'status': 'connected'})

@socketio.on('disconnect')
def handle_disconnect():
    """클라이언트 연결 해제"""
    logger.info('Client disconnected')

@socketio.on('start_monitoring')
def handle_start_monitoring():
    """모니터링 시작"""
    global monitoring_active, monitoring_thread, monitoring_data

    with monitor_lock:
        if not monitoring_active:
            monitoring_active = True
            monitoring_data['history'].clear()
            monitoring_data['start_time'] = datetime.now()
            monitoring_data['latest'] = None

            monitoring_thread = threading.Thread(target=monitoring_loop, daemon=True)
            monitoring_thread.start()

            emit('monitoring_status', {
                'active': True,
                'start_time': monitoring_data['start_time'].isoformat()
            }, broadcast=True)
            logger.info('Monitoring started')

@socketio.on('stop_monitoring')
def handle_stop_monitoring():
    """모니터링 중지"""
    global monitoring_active

    with monitor_lock:
        monitoring_active = False
        data_points = len(monitoring_data['history'])

    emit('monitoring_status', {
        'active': False,
        'data_points': data_points
    }, broadcast=True)
    logger.info('Monitoring stopped')

@socketio.on('request_current_data')
def handle_request_data():
    """현재 데이터 요청"""
    data = collect_all_data()
    emit('system_data', data)

# ==================== Main ====================

if __name__ == '__main__':
    print('=' * 50)
    print('  시스템 리소스 모니터링 서버')
    print('  http://localhost:5000 에서 접속하세요')
    print('=' * 50)

    # 환경 변수에서 debug 모드 설정 (기본값: False)
    debug_mode = os.getenv('FLASK_ENV', 'production') == 'development'
    port = int(os.getenv('PORT', 5000))

    # 서버 실행
    socketio.run(app, host='0.0.0.0', port=port, debug=debug_mode, allow_unsafe_werkzeug=False)
