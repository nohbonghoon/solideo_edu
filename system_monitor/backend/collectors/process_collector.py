"""프로세스 데이터 수집 모듈"""
import psutil

class ProcessCollector:
    """프로세스 관련 시스템 정보를 수집하는 클래스"""
    
    def __init__(self, top_count: int = 10):
        self.top_count = top_count
    
    def collect(self) -> dict:
        """프로세스 정보를 수집하여 반환"""
        try:
            processes = []
            
            for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent', 'status']):
                try:
                    info = proc.info
                    processes.append({
                        'pid': info['pid'],
                        'name': info['name'],
                        'cpu_percent': round(info['cpu_percent'] or 0, 1),
                        'memory_percent': round(info['memory_percent'] or 0, 1),
                        'status': info['status']
                    })
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            
            # CPU 사용률 기준 상위 프로세스
            top_cpu = sorted(processes, key=lambda x: x['cpu_percent'], reverse=True)[:self.top_count]
            
            # 메모리 사용률 기준 상위 프로세스
            top_memory = sorted(processes, key=lambda x: x['memory_percent'], reverse=True)[:self.top_count]
            
            return {
                'total_count': len(processes),
                'top_cpu': top_cpu,
                'top_memory': top_memory
            }
        except Exception as e:
            return {
                'total_count': 0,
                'top_cpu': [],
                'top_memory': [],
                'error': str(e)
            }
