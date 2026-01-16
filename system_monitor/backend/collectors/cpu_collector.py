"""CPU 데이터 수집 모듈"""
import psutil
import platform

class CPUCollector:
    """CPU 관련 시스템 정보를 수집하는 클래스"""
    
    def __init__(self):
        self.previous_cpu_percent = 0
        
    def collect(self) -> dict:
        """CPU 정보를 수집하여 반환"""
        try:
            # CPU 사용률
            cpu_percent = psutil.cpu_percent(interval=0)
            per_core = psutil.cpu_percent(interval=0, percpu=True)
            
            # CPU 주파수
            freq = psutil.cpu_freq()
            current_freq = freq.current if freq else 0
            max_freq = freq.max if freq else 0
            
            # CPU 코어 수
            physical_cores = psutil.cpu_count(logical=False)
            logical_cores = psutil.cpu_count(logical=True)
            
            # CPU 온도 (Windows에서는 제한적)
            temperature = self._get_temperature()
            
            # CPU 시간 정보
            cpu_times = psutil.cpu_times()
            
            return {
                'percent': round(cpu_percent, 1),
                'per_core': [round(p, 1) for p in per_core],
                'frequency': {
                    'current': round(current_freq, 0),
                    'max': round(max_freq, 0)
                },
                'cores': {
                    'physical': physical_cores,
                    'logical': logical_cores
                },
                'temperature': temperature,
                'times': {
                    'user': round(cpu_times.user, 2),
                    'system': round(cpu_times.system, 2),
                    'idle': round(cpu_times.idle, 2)
                }
            }
        except Exception as e:
            return {
                'percent': 0,
                'per_core': [],
                'frequency': {'current': 0, 'max': 0},
                'cores': {'physical': 0, 'logical': 0},
                'temperature': None,
                'times': {'user': 0, 'system': 0, 'idle': 0},
                'error': str(e)
            }
    
    def _get_temperature(self) -> float | None:
        """CPU 온도를 가져옴 (플랫폼별 처리)"""
        try:
            if platform.system() == 'Windows':
                # Windows에서는 WMI나 외부 라이브러리 필요
                # 기본적으로 None 반환
                try:
                    import wmi
                    w = wmi.WMI(namespace="root\\wmi")
                    temperature_info = w.MSAcpi_ThermalZoneTemperature()[0]
                    temp = (temperature_info.CurrentTemperature / 10.0) - 273.15
                    return round(temp, 1)
                except:
                    return None
            else:
                # Linux/Mac
                temps = psutil.sensors_temperatures()
                if 'coretemp' in temps:
                    return round(temps['coretemp'][0].current, 1)
                elif temps:
                    first_sensor = list(temps.values())[0]
                    if first_sensor:
                        return round(first_sensor[0].current, 1)
                return None
        except:
            return None
