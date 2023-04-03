import psutil
from utils import logger

def check_temperature():
    temp_status = "normal"
    try:
        temperatures = psutil.sensors_temperatures()
        for name, entries in temperatures.items():
            for entry in entries:
                if entry.high and entry.current:
                    if entry.current >= entry.high:
                        temp_status = "critical"
                    elif entry.current >= entry.critical - 10:
                        temp_status = "warning"
                else:
                    # logger.warning(f"Failed to read current and high values of temperature for {entry}")
                    pass
    except Exception as e:
        logger.error(f"Failed to check temperature: {e}")
    return temp_status

def check_memory():
    memory_status = "normal"
    try:
        memory_info = psutil.virtual_memory()
        memory_percentage = memory_info.percent
        if memory_percentage >= 90:
            memory_status = "critical"
        elif memory_percentage >= 75:
            memory_status = "warning"
    except Exception as e:
        logger.error(f"Failed to check memory: {e}")
    return memory_status

def check_cpu():
    cpu_status = "normal"
    try:
        cpu_percentage = psutil.cpu_percent(interval=1)
        if cpu_percentage >= 90:
            cpu_status = "critical"
        elif cpu_percentage >= 75:
            cpu_status = "warning"
    except Exception as e:
        logger.error(f"Failed to check CPU usage: {e}")
    return cpu_status

def monitor_system_health():
    system_health_status = "normal"
    temp_status = check_temperature()
    memory_status = check_memory()
    cpu_status = check_cpu()
    if "critical" in [temp_status,memory_status,cpu_status]:
        system_health_status = "critical"
        logger.error(f"System health is critical: temperature status: {temp_status},memory_status: {memory_status},cpu_status: {cpu_status}")
    elif "warning" in [temp_status,memory_status,cpu_status]:
        system_health_status = "warning"
        logger.warning(f"System health is stressed: temperature status: {temp_status},memory_status: {memory_status},cpu_status: {cpu_status}")
    return system_health_status
