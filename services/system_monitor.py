from perception.device_monitor import snapshot

class SystemMonitor:
    def get_status(self):
        data=snapshot()
        data["health"]="normal" if data["memory_percent"]<90 else "memory usage high"
        return data
