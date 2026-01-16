"""메모리 데이터 수집 모듈"""
import psutil

class MemoryCollector:
    """메모리 관련 시스템 정보를 수집하는 클래스"""
    
    def collect(self) -> dict:
        """메모리 정보를 수집하여 반환"""
        try:
            # 가상 메모리 (RAM)
            virtual = psutil.virtual_memory()
            
            # 스왑 메모리
            swap = psutil.swap_memory()
            
            return {
                'virtual': {
                    'total': self._bytes_to_gb(virtual.total),
                    'available': self._bytes_to_gb(virtual.available),
                    'used': self._bytes_to_gb(virtual.used),
                    'free': self._bytes_to_gb(virtual.free),
                    'percent': round(virtual.percent, 1),
                    'total_bytes': virtual.total,
                    'used_bytes': virtual.used
                },
                'swap': {
                    'total': self._bytes_to_gb(swap.total),
                    'used': self._bytes_to_gb(swap.used),
                    'free': self._bytes_to_gb(swap.free),
                    'percent': round(swap.percent, 1)
                }
            }
        except Exception as e:
            return {
                'virtual': {
                    'total': 0, 'available': 0, 'used': 0, 
                    'free': 0, 'percent': 0
                },
                'swap': {
                    'total': 0, 'used': 0, 'free': 0, 'percent': 0
                },
                'error': str(e)
            }
    
    def _bytes_to_gb(self, bytes_value: int) -> float:
        """바이트를 GB로 변환"""
        return round(bytes_value / (1024 ** 3), 2)
