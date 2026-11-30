import psutil


class MemoryMonitor:
    def get_stats(self):
        memory = psutil.virtual_memory()

        return {
            "used": memory.used / 1024**3,
            "total": memory.total / 1024**3,
            "utilization": memory.percent,
        }