"""GPU 데이터 수집 모듈"""
import platform

class GPUCollector:
    """GPU 관련 시스템 정보를 수집하는 클래스"""

    def __init__(self):
        self.nvidia_available = False
        self.pynvml_initialized = False
        self.pynvml = None
        self._init_nvidia()
    
    def _init_nvidia(self):
        """NVIDIA GPU 라이브러리 초기화"""
        try:
            import pynvml
            pynvml.nvmlInit()
            self.pynvml = pynvml
            self.pynvml_initialized = True
            self.nvidia_available = True
        except:
            self.nvidia_available = False
            self.pynvml = None
    
    def collect(self) -> dict:
        """GPU 정보를 수집하여 반환"""
        gpus = []
        
        # NVIDIA GPU 수집
        if self.nvidia_available:
            nvidia_gpus = self._collect_nvidia()
            gpus.extend(nvidia_gpus)
        
        # GPUtil 시도 (백업)
        if not gpus:
            gputil_gpus = self._collect_gputil()
            gpus.extend(gputil_gpus)
        
        # GPU가 없는 경우 기본값 반환
        if not gpus:
            return {
                'available': False,
                'gpus': [],
                'message': 'No GPU detected or GPU monitoring not available'
            }
        
        return {
            'available': True,
            'gpus': gpus,
            'count': len(gpus)
        }
    
    def _collect_nvidia(self) -> list:
        """NVIDIA GPU 정보 수집 (pynvml 사용)"""
        gpus = []
        try:
            if not self.pynvml:
                return gpus

            pynvml = self.pynvml
            device_count = pynvml.nvmlDeviceGetCount()
            
            for i in range(device_count):
                handle = pynvml.nvmlDeviceGetHandleByIndex(i)
                
                # GPU 이름
                name = pynvml.nvmlDeviceGetName(handle)
                if isinstance(name, bytes):
                    name = name.decode('utf-8')
                
                # 메모리 정보
                memory = pynvml.nvmlDeviceGetMemoryInfo(handle)
                memory_total = memory.total / (1024 ** 3)  # GB
                memory_used = memory.used / (1024 ** 3)  # GB
                memory_free = memory.free / (1024 ** 3)  # GB
                memory_percent = (memory.used / memory.total) * 100
                
                # GPU 사용률
                try:
                    utilization = pynvml.nvmlDeviceGetUtilizationRates(handle)
                    gpu_percent = utilization.gpu
                    memory_util = utilization.memory
                except:
                    gpu_percent = 0
                    memory_util = 0
                
                # 온도
                try:
                    temperature = pynvml.nvmlDeviceGetTemperature(
                        handle, pynvml.NVML_TEMPERATURE_GPU
                    )
                except:
                    temperature = None
                
                # 전력 소비
                try:
                    power = pynvml.nvmlDeviceGetPowerUsage(handle) / 1000  # Watts
                    power_limit = pynvml.nvmlDeviceGetPowerManagementLimit(handle) / 1000
                except:
                    power = None
                    power_limit = None
                
                # 클럭 속도
                try:
                    clock_graphics = pynvml.nvmlDeviceGetClockInfo(
                        handle, pynvml.NVML_CLOCK_GRAPHICS
                    )
                    clock_memory = pynvml.nvmlDeviceGetClockInfo(
                        handle, pynvml.NVML_CLOCK_MEM
                    )
                except:
                    clock_graphics = None
                    clock_memory = None
                
                gpus.append({
                    'index': i,
                    'name': name,
                    'percent': round(gpu_percent, 1),
                    'memory': {
                        'total': round(memory_total, 2),
                        'used': round(memory_used, 2),
                        'free': round(memory_free, 2),
                        'percent': round(memory_percent, 1)
                    },
                    'temperature': temperature,
                    'power': {
                        'current': round(power, 1) if power else None,
                        'limit': round(power_limit, 1) if power_limit else None
                    },
                    'clock': {
                        'graphics': clock_graphics,
                        'memory': clock_memory
                    }
                })
                
        except Exception as e:
            pass
        
        return gpus
    
    def _collect_gputil(self) -> list:
        """GPUtil을 사용한 GPU 정보 수집 (백업)"""
        gpus = []
        try:
            import GPUtil
            
            gpu_list = GPUtil.getGPUs()
            
            for gpu in gpu_list:
                gpus.append({
                    'index': gpu.id,
                    'name': gpu.name,
                    'percent': round(gpu.load * 100, 1),
                    'memory': {
                        'total': round(gpu.memoryTotal / 1024, 2),
                        'used': round(gpu.memoryUsed / 1024, 2),
                        'free': round(gpu.memoryFree / 1024, 2),
                        'percent': round((gpu.memoryUsed / gpu.memoryTotal) * 100, 1)
                    },
                    'temperature': gpu.temperature,
                    'power': {'current': None, 'limit': None},
                    'clock': {'graphics': None, 'memory': None}
                })
                
        except Exception as e:
            pass
        
        return gpus
    
    def __del__(self):
        """정리 작업"""
        if self.pynvml_initialized and self.pynvml:
            try:
                self.pynvml.nvmlShutdown()
            except:
                pass
