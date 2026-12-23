import psutil


class CPUMonitor:
    def get_stats(self):
        frequency = psutil.cpu_freq()

        return {
            "utilization": psutil.cpu_percent(),
            "physical_cores": psutil.cpu_count(logical=False),
            "logical_cores": psutil.cpu_count(logical=True),
            "frequency": frequency.current if frequency else 0,
        }