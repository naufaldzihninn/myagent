# 🤖 Personal AI Agent (Local CLI)

[![Python](https://img.shields.io/badge/Python-3.10+-blue?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![LangChain](https://img.shields.io/badge/LangChain-v0.3-green?style=for-the-badge)](https://www.langchain.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)](https://opensource.org/licenses/MIT)

Asisten AI berbasis CLI yang berjalan di lingkungan lokal PC Anda. Agent ini memiliki kemampuan untuk "berpikir" (*reasoning*), mengakses sistem file lokal secara aman, memantau resource hardware, dan menjangkau informasi terbaru di internet secara real-time.

---

## ✨ Fitur Utama

- **📂 AI Workspace File Manager**: Manipulasi file (Create, Read, Update, Delete) di dalam folder `workspace/` secara aman (Sandboxed).
- **🌐 Real-time Web Search & Scraper**: Pencarian informasi terbaru via DuckDuckGo dan ekstraksi konten web menggunakan BeautifulSoup.
- **🖥️ System Resource Monitor**: Memantau penggunaan CPU, RAM, dan kapasitas penyimpanan PC secara langsung.
- **🧠 Session & Context Memory**: Penyimpanan riwayat percakapan menggunakan SQLite, memungkinkan Agent untuk mengingat konteks diskusi lintas sesi.
- **🛡️ Aman & Terkendali**: Operasi penghapusan file memerlukan konfirmasi manual, dan akses file dibatasi hanya pada direktori tertentu.
- **🎨 Rich CLI Interface**: Tampilan terminal yang intuitif dan modern menggunakan library `Rich`.

---

## 🛠️ Tech Stack

- **Core**: Python 3.10+
- **LLM Orchestration**: [LangChain](https://www.langchain.com/)
- **LLM Backend**: Google Gemini / OpenAI GPT
- **UI/UX**: [Rich](https://github.com/Textualize/rich)
- **Tools**:
  - `duckduckgo-search` (Web Search)
  - `beautifulsoup4` (Scraping)
  - `psutil` (System Monitoring)
  - `sqlite3` (Memory Persistence)

---

## 🚀 Instalasi & Persiapan

### 1. Prasyarat
Pastikan Anda sudah menginstal Python 3.10 atau versi yang lebih baru.

### 2. Kloning Repositori
```bash
git clone <repository-url>
cd myagent
```

### 3. Instalasi Dependensi
Gunakan pip untuk menginstal semua library yang diperlukan:
```bash
pip install -r requirements.txt
```

### 4. Konfigurasi Environment
Salin file `.env.example` menjadi `.env` dan masukkan API Key Anda:
```bash
cp .env.example .env
```
Isi variabel berikut di dalam `.env`:
- `GOOGLE_API_KEY` (jika menggunakan Gemini)
- `OPENAI_API_KEY` (jika menggunakan OpenAI)
- `LLM_PROVIDER` (pilih `gemini` atau `openai`)
- `AGENT_NAME` (opsional, default: "Jarvis")

---

## 🎮 Cara Penggunaan

Jalankan agent dengan perintah:
```bash
python main.py
```

### Perintah Khusus di CLI:
- `/help`: Menampilkan menu bantuan.
- `/sessions`: Melihat daftar sesi percakapan yang tersimpan.
- `/switch`: Mengganti sesi yang sedang aktif.
- `/clear`: Membersihkan layar terminal.
- `/exit`: Keluar dari aplikasi.

---

## 🔒 Keamanan & Batasan

- **Sandboxing**: Agent hanya dapat melakukan operasi file di dalam folder `./workspace/`. Segala upaya untuk mengakses file di luar folder ini akan diblokir.
- **Konfirmasi**: Setiap perintah `delete` (hapus file) akan meminta persetujuan manual dari pengguna sebelum dieksekusi.
- **Privacy**: Semua data memori disimpan secara lokal di file `agent_memory.db`.

---

## 📂 Struktur Proyek

```text
myagent/
├── agent/                # Logika inti Agent & Tools
│   ├── tools/            # Implementasi Tools (File, Web, System)
│   ├── core.py           # Orchestration LangChain
│   └── memory.py         # Manajemen Database SQLite
├── workspace/            # Folder kerja khusus untuk AI (Sandboxed)
├── main.py               # Entry point aplikasi CLI
├── requirements.txt      # Daftar dependensi Python
├── .env                  # Konfigurasi API Key & Environment
└── agent_memory.db       # Database riwayat percakapan (Local)
```

---

## 📝 Kontribusi
Kontribusi selalu terbuka! Silakan buat *Issue* atau *Pull Request* jika Anda memiliki ide untuk pengembangan tool baru atau perbaikan fitur.

---

*Dibuat dengan ❤️ untuk kemudahan alur kerja developer.*
