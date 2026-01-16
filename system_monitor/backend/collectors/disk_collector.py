"""디스크 데이터 수집 모듈"""
import psutil
import time

class DiskCollector:
    """디스크 관련 시스템 정보를 수집하는 클래스"""
    
    def __init__(self):
        self.previous_io = None
        self.previous_time = None
    
    def collect(self) -> dict:
        """디스크 정보를 수집하여 반환"""
        try:
            # 파티션 정보
            partitions = self._get_partitions()
            
            # I/O 통계
            io_stats = self._get_io_stats()
            
            return {
                'partitions': partitions,
                'io': io_stats
            }
        except Exception as e:
            return {
                'partitions': [],
                'io': {
                    'read_bytes': 0, 'write_bytes': 0,
                    'read_speed': 0, 'write_speed': 0
                },
                'error': str(e)
            }
    
    def _get_partitions(self) -> list:
        """파티션 정보 수집"""
        partitions = []
        
        for partition in psutil.disk_partitions():
            try:
                usage = psutil.disk_usage(partition.mountpoint)
                partitions.append({
                    'device': partition.device,
                    'mountpoint': partition.mountpoint,
                    'fstype': partition.fstype,
                    'total': self._bytes_to_gb(usage.total),
                    'used': self._bytes_to_gb(usage.used),
                    'free': self._bytes_to_gb(usage.free),
                    'percent': round(usage.percent, 1)
                })
            except (PermissionError, OSError):
                # 접근 불가 파티션 스킵
                continue
        
        return partitions
    
    def _get_io_stats(self) -> dict:
        """디스크 I/O 통계 수집"""
        current_io = psutil.disk_io_counters()
        current_time = time.time()
        
        read_speed = 0
        write_speed = 0
        
        if self.previous_io and self.previous_time:
            time_delta = current_time - self.previous_time
            if time_delta > 0:
                read_speed = (current_io.read_bytes - self.previous_io.read_bytes) / time_delta
                write_speed = (current_io.write_bytes - self.previous_io.write_bytes) / time_delta
        
        self.previous_io = current_io
        self.previous_time = current_time
        
        return {
            'read_bytes': current_io.read_bytes,
            'write_bytes': current_io.write_bytes,
            'read_count': current_io.read_count,
            'write_count': current_io.write_count,
            'read_speed': round(read_speed / (1024 * 1024), 2),  # MB/s
            'write_speed': round(write_speed / (1024 * 1024), 2)  # MB/s
        }
    
    def _bytes_to_gb(self, bytes_value: int) -> float:
        """바이트를 GB로 변환"""
        return round(bytes_value / (1024 ** 3), 2)
