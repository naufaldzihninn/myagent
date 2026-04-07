import psutil
from langchain.tools import tool
from agent.memory import save_tool_log


@tool
def check_system_resources() -> str:
    """
    Cek status resource PC saat ini: penggunaan CPU, RAM, dan penyimpanan (disk).
    Gunakan tool ini jika user bertanya soal performa atau kondisi PC.
    """
    try:
        # CPU
        cpu_percent = psutil.cpu_percent(interval=1)
        cpu_count = psutil.cpu_count(logical=True)

        # RAM
        ram = psutil.virtual_memory()
        ram_total_gb = ram.total / (1024 ** 3)
        ram_used_gb = ram.used / (1024 ** 3)
        ram_available_gb = ram.available / (1024 ** 3)
        ram_percent = ram.percent

        # Disk — ambil partisi utama
        disk = psutil.disk_usage("/")
        disk_total_gb = disk.total / (1024 ** 3)
        disk_used_gb = disk.used / (1024 ** 3)
        disk_free_gb = disk.free / (1024 ** 3)
        disk_percent = disk.percent

        result = f"""Status Resource PC:

CPU:
  - Penggunaan  : {cpu_percent}%
  - Jumlah Core : {cpu_count} logical cores

RAM:
  - Total       : {ram_total_gb:.1f} GB
  - Terpakai    : {ram_used_gb:.1f} GB ({ram_percent}%)
  - Tersedia    : {ram_available_gb:.1f} GB

Disk (Drive Utama):
  - Total       : {disk_total_gb:.1f} GB
  - Terpakai    : {disk_used_gb:.1f} GB ({disk_percent}%)
  - Tersedia    : {disk_free_gb:.1f} GB"""

        save_tool_log(None, "check_system_resources", "N/A", result)
        return result
    except Exception as e:
        save_tool_log(None, "check_system_resources", "N/A", str(e), "error")
        return f"Error mengambil info sistem: {e}"
