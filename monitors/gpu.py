import pynvml


class GPUMonitor:
    def __init__(self, index=0):
        pynvml.nvmlInit()
        self.handle = pynvml.nvmlDeviceGetHandleByIndex(index)

    def get_stats(self):
        memory = pynvml.nvmlDeviceGetMemoryInfo(self.handle)
        utilization = pynvml.nvmlDeviceGetUtilizationRates(self.handle)

        return {
            "name": pynvml.nvmlDeviceGetName(self.handle),
            "utilization": utilization.gpu,
            "temperature": pynvml.nvmlDeviceGetTemperature(
                self.handle, pynvml.NVML_TEMPERATURE_GPU
            ),
            "memory_used": memory.used / 1024**3,
            "memory_total": memory.total / 1024**3,
            "power": pynvml.nvmlDeviceGetPowerUsage(self.handle) / 1000,
            "power_limit": pynvml.nvmlDeviceGetEnforcedPowerLimit(
                self.handle
            ) / 1000,
            "clock": pynvml.nvmlDeviceGetClockInfo(
                self.handle, pynvml.NVML_CLOCK_GRAPHICS
            ),
        }

    def close(self):
        pynvml.nvmlShutdown()