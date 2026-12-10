import platform
import psutil

def get_device_summary():
    try:
        memory=psutil.virtual_memory()
        ram=f"{round(memory.total/(1024**3),1)} GB total, {int(memory.percent)}% used"
    except Exception: ram="unavailable"
    return f"OS: {platform.system()} {platform.release()}; Python: {platform.python_version()}; RAM: {ram}."

def get_resource_snapshot():
    try:
        mem=psutil.virtual_memory()
        return {"cpu_percent":psutil.cpu_percent(interval=0.15),"memory_percent":mem.percent,
                "memory_total_gb":round(mem.total/(1024**3),1),"platform":platform.platform()}
    except Exception: return {"platform":platform.platform()}
