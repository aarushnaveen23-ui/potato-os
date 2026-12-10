import psutil

def snapshot():
    memory=psutil.virtual_memory()
    disk=psutil.disk_usage("/")
    return {
      "cpu_percent":psutil.cpu_percent(interval=0.1),
      "memory_percent":memory.percent,
      "memory_total_gb":round(memory.total/(1024**3),1),
      "disk_percent":disk.percent,
    }
