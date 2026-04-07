import os
from langchain.tools import tool
from agent.memory import save_tool_log

WORKSPACE_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "workspace")


def _safe_path(filename: str) -> str:
    """Validasi dan kembalikan path yang aman di dalam workspace."""
    # Normalisasi path dan pastikan tidak keluar dari workspace
    target = os.path.realpath(os.path.join(WORKSPACE_DIR, filename))
    workspace_real = os.path.realpath(WORKSPACE_DIR)

    if not target.startswith(workspace_real + os.sep) and target != workspace_real:
        raise PermissionError(f"Akses ditolak: '{filename}' berada di luar folder workspace.")

    return target


@tool
def list_workspace_files(subfolder: str = "") -> str:
    """
    Tampilkan daftar file dan folder yang ada di dalam workspace.
    Gunakan subfolder untuk melihat isi subfolder tertentu (opsional).
    """
    try:
        target = _safe_path(subfolder) if subfolder else WORKSPACE_DIR
        os.makedirs(target, exist_ok=True)

        items = os.listdir(target)
        if not items:
            result = f"Folder workspace{'/' + subfolder if subfolder else ''} kosong."
        else:
            lines = []
            for item in sorted(items):
                full = os.path.join(target, item)
                tag = "[DIR] " if os.path.isdir(full) else "[FILE]"
                size = f" ({os.path.getsize(full)} bytes)" if os.path.isfile(full) else ""
                lines.append(f"  {tag} {item}{size}")
            result = f"Isi workspace{'/' + subfolder if subfolder else ''}:\n" + "\n".join(lines)

        save_tool_log(None, "list_workspace_files", subfolder or ".", result)
        return result
    except Exception as e:
        save_tool_log(None, "list_workspace_files", subfolder, str(e), "error")
        return f"Error: {e}"


@tool
def read_file(filename: str) -> str:
    """
    Baca isi file di dalam workspace. Berikan nama file atau path relatif dari workspace.
    Contoh: 'notes.txt' atau 'subfolder/data.py'
    """
    try:
        path = _safe_path(filename)
        if not os.path.exists(path):
            return f"File '{filename}' tidak ditemukan di workspace."
        if os.path.isdir(path):
            return f"'{filename}' adalah folder, bukan file."

        with open(path, "r", encoding="utf-8") as f:
            content = f.read()

        result = f"=== Isi file: {filename} ===\n{content}"
        save_tool_log(None, "read_file", filename, f"Berhasil membaca ({len(content)} karakter)")
        return result
    except Exception as e:
        save_tool_log(None, "read_file", filename, str(e), "error")
        return f"Error membaca file: {e}"


@tool
def create_or_update_file(filename: str, content: str) -> str:
    """
    Buat file baru atau update isi file yang sudah ada di workspace.
    Gunakan path relatif dari workspace. Subfolder akan dibuat otomatis jika belum ada.
    Contoh filename: 'notes.txt', 'code/script.py'
    """
    try:
        path = _safe_path(filename)
        os.makedirs(os.path.dirname(path), exist_ok=True)

        action = "diupdate" if os.path.exists(path) else "dibuat"
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)

        result = f"File '{filename}' berhasil {action} ({len(content)} karakter)."
        save_tool_log(None, "create_or_update_file", filename, result)
        return result
    except Exception as e:
        save_tool_log(None, "create_or_update_file", filename, str(e), "error")
        return f"Error menulis file: {e}"


@tool
def delete_file(filename: str) -> str:
    """
    Hapus file dari workspace. PENTING: Tool ini hanya boleh dipanggil setelah
    mendapatkan konfirmasi eksplisit dari user. Pastikan user sudah setuju sebelum memanggil tool ini.
    """
    try:
        path = _safe_path(filename)
        if not os.path.exists(path):
            return f"File '{filename}' tidak ditemukan."

        os.remove(path)
        result = f"File '{filename}' berhasil dihapus."
        save_tool_log(None, "delete_file", filename, result)
        return result
    except Exception as e:
        save_tool_log(None, "delete_file", filename, str(e), "error")
        return f"Error menghapus file: {e}"


@tool
def append_to_file(filename: str, content: str) -> str:
    """
    Tambahkan teks ke bagian akhir file yang sudah ada di workspace.
    Berguna untuk menambah data ke log atau catatan tanpa menimpa isi yang lama.
    """
    try:
        path = _safe_path(filename)
        os.makedirs(os.path.dirname(path), exist_ok=True)

        with open(path, "a", encoding="utf-8") as f:
            f.write(content)

        result = f"Konten berhasil ditambahkan ke '{filename}' ({len(content)} karakter baru)."
        save_tool_log(None, "append_to_file", filename, result)
        return result
    except Exception as e:
        save_tool_log(None, "append_to_file", filename, str(e), "error")
        return f"Error append file: {e}"
