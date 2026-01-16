"""네트워크 데이터 수집 모듈"""
import psutil
import time

class NetworkCollector:
    """네트워크 관련 시스템 정보를 수집하는 클래스"""
    
    def __init__(self):
        self.previous_io = None
        self.previous_time = None
    
    def collect(self) -> dict:
        """네트워크 정보를 수집하여 반환"""
        try:
            # 전체 네트워크 I/O
            io_stats = self._get_io_stats()
            
            # 인터페이스별 정보
            interfaces = self._get_interfaces()
            
            # 연결 정보
            connections = self._get_connections()
            
            return {
                'io': io_stats,
                'interfaces': interfaces,
                'connections': connections
            }
        except Exception as e:
            return {
                'io': {
                    'bytes_sent': 0, 'bytes_recv': 0,
                    'upload_speed': 0, 'download_speed': 0
                },
                'interfaces': [],
                'connections': {'total': 0},
                'error': str(e)
            }
    
    def _get_io_stats(self) -> dict:
        """네트워크 I/O 통계 수집"""
        current_io = psutil.net_io_counters()
        current_time = time.time()
        
        upload_speed = 0
        download_speed = 0
        
        if self.previous_io and self.previous_time:
            time_delta = current_time - self.previous_time
            if time_delta > 0:
                upload_speed = (current_io.bytes_sent - self.previous_io.bytes_sent) / time_delta
                download_speed = (current_io.bytes_recv - self.previous_io.bytes_recv) / time_delta
        
        self.previous_io = current_io
        self.previous_time = current_time
        
        return {
            'bytes_sent': current_io.bytes_sent,
            'bytes_recv': current_io.bytes_recv,
            'packets_sent': current_io.packets_sent,
            'packets_recv': current_io.packets_recv,
            'upload_speed': round(upload_speed / (1024 * 1024), 2),  # MB/s
            'download_speed': round(download_speed / (1024 * 1024), 2),  # MB/s
            'total_sent_gb': round(current_io.bytes_sent / (1024 ** 3), 2),
            'total_recv_gb': round(current_io.bytes_recv / (1024 ** 3), 2)
        }
    
    def _get_interfaces(self) -> list:
        """네트워크 인터페이스 정보"""
        interfaces = []
        
        try:
            stats = psutil.net_if_stats()
            addrs = psutil.net_if_addrs()
            io_counters = psutil.net_io_counters(pernic=True)
            
            for name, stat in stats.items():
                interface = {
                    'name': name,
                    'is_up': stat.isup,
                    'speed': stat.speed,  # Mbps
                    'addresses': []
                }
                
                # IP 주소 정보
                if name in addrs:
                    for addr in addrs[name]:
                        if addr.family.name == 'AF_INET':
                            interface['addresses'].append({
                                'type': 'IPv4',
                                'address': addr.address
                            })
                        elif addr.family.name == 'AF_INET6':
                            interface['addresses'].append({
                                'type': 'IPv6',
                                'address': addr.address
                            })
                
                # 인터페이스별 I/O
                if name in io_counters:
                    io = io_counters[name]
                    interface['io'] = {
                        'bytes_sent': io.bytes_sent,
                        'bytes_recv': io.bytes_recv
                    }
                
                interfaces.append(interface)
        except:
            pass
        
        return interfaces
    
    def _get_connections(self) -> dict:
        """네트워크 연결 정보"""
        try:
            connections = psutil.net_connections()
            
            status_count = {}
            for conn in connections:
                status = conn.status
                status_count[status] = status_count.get(status, 0) + 1
            
            return {
                'total': len(connections),
                'by_status': status_count
            }
        except:
            return {'total': 0, 'by_status': {}}
