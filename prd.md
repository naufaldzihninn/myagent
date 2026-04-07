# PRD — Personal AI Agent (Local CLI)

---

## 1. Overview

Aplikasi ini membangun sistem **Personal AI Agent** berbasis CLI yang berjalan di lingkungan lokal. Masalah utama yang ingin diselesaikan adalah keterbatasan AI publik yang tidak memiliki akses ke sistem operasi lokal pengguna, tidak bisa membaca spesifikasi hardware secara langsung, dan memiliki batasan pengetahuan waktu (*knowledge cutoff*).

Tujuan utama adalah menyediakan asisten virtual berbasis teks bagi **Developer Tunggal** yang mampu berpikir (*reasoning*), mengambil keputusan, dan mengeksekusi aksi nyata melalui tools spesifik — seperti membaca/menulis file, memantau resource PC, dan melakukan web search untuk mendapatkan data real-time.

---

## 2. Requirements

| Kategori | Detail |
|---|---|
| **Aksesibilitas** | Diakses via Terminal / CLI di desktop lokal |
| **Pengguna** | Satu pengguna (Developer/Admin) dengan akses penuh ke environment lokal |
| **Input** | Text Prompting (percakapan bahasa natural) |
| **Prompt System** | Memisahkan antara System Prompt (instruksi inti) dan User Prompt (perintah pengguna) |
| **Notifikasi** | Status eksekusi tools ditampilkan real-time di layar (misal: `[Tool] Searching the web...`) |

---

## 3. Tech Stack

| Komponen | Pilihan |
|---|---|
| **Bahasa** | Python |
| **LLM Backend** | Cloud API (Google Gemini / OpenAI GPT) |
| **Orchestration Framework** | LangChain |
| **Web Search** | DuckDuckGo Search (`duckduckgo-search`) |
| **Web Scraping** | BeautifulSoup + Requests |
| **System Monitor** | `psutil` |
| **Interface** | CLI (Command Line Interface) |
| **Database** | SQLite (via `sqlite3` / SQLAlchemy) |

---

## 4. Core Features (MVP)

### 4.1 Sistem Manajemen Prompt
- Konfigurasi **System Prompt** yang bisa diubah (mendefinisikan persona, Positive Prompt, Negative Prompt) via file konfigurasi (`config.yaml` atau `.env`).
- Menerima dan memproses **User Prompt** secara dinamis di setiap giliran percakapan.

### 4.2 Tool: Workspace File Manager (CRUD)
- AI dapat membaca isi folder `workspace/` yang sudah ditentukan (sandboxed — tidak bisa akses di luar folder ini).
- AI dapat **membuat, membaca, mengubah** file (`.txt`, `.md`, `.py`, dsb.).
- Operasi **delete** tetap meminta konfirmasi pengguna sebelum dieksekusi (`[Confirm] Hapus file X? (y/n)`).

### 4.3 Tool: Real-time Web Search & Scraper
- AI melakukan pencarian internet via **DuckDuckGo** jika membutuhkan konteks waktu sekarang.
- AI dapat melakukan scraping teks dari URL hasil pencarian menggunakan **BeautifulSoup** untuk merangkum isinya.
- Rate limit: maks **5 request per query** untuk menghindari throttling.

### 4.4 Tool: System Resource Monitor
- AI dapat mengecek status PC host menggunakan **`psutil`**:
  - Penggunaan CPU (%)
  - Sisa RAM (GB)
  - Kapasitas penyimpanan (GB used / total)

### 4.5 Session & Context Memory
- Sistem menyimpan riwayat percakapan di **SQLite** agar AI ingat konteks di dalam satu sesi (*Session Stateful*).
- Pengguna dapat memulai sesi baru atau melanjutkan sesi lama berdasarkan `session_name`.

---

## 5. User Flow

```
1. Inisialisasi
   Developer menjalankan: python main.py

2. Konfigurasi (Opsional)
   Developer mengatur System Prompt via config.yaml
   (contoh: "Kamu adalah asisten koding. Selalu gunakan Python best practices.")

3. Input Task
   Developer mengetik perintah di CLI:
   > Cari berita teknologi terbaru hari ini dan simpan rangkumannya ke file berita.txt

4. Proses Agent (Agentic Loop)
   [Thinking] AI menerima perintah...
   [Tool] web_search("berita teknologi terbaru 2026")
   [Tool] scrape_url("https://...")
   [Tool] create_file("berita.txt", ringkasan)

5. Output
   AI: "Bro, berita teknologi terbaru udah gue rangkum dan simpan di workspace/berita.txt!"
```

---

## 6. Architecture

Alur data sistem mengikuti pola **Agentic Loop** dari LangChain:

```mermaid
sequenceDiagram
    participant User as Developer (Terminal)
    participant Agent as AI Agent (LangChain)
    participant LLM as Cloud LLM API (Gemini/GPT)
    participant Tools as Python Tools (OS, Web, File)

    Note over User, Tools: Agentic Loop — Tool Use Pattern

    User->>Agent: Input Prompt ("Cari spek PC dan simpan di PC.txt")
    Agent->>LLM: Kirim Prompt + System Prompt + Daftar Tools
    LLM-->>Agent: Action: Panggil Tool `system_monitor()`
    Agent->>Tools: Eksekusi system_monitor()
    Tools-->>Agent: Return: "CPU 40%, RAM Sisa 16GB"
    Agent->>LLM: Kirim Hasil Observasi Tool
    LLM-->>Agent: Action: Panggil Tool `create_file("PC.txt", data)`
    Agent->>Tools: Tulis file ke folder workspace/
    Tools-->>Agent: Return: "Success"
    Agent->>LLM: Kirim Hasil Observasi Tool
    LLM-->>Agent: Final Answer: "File PC.txt berhasil dibuat!"
    Agent-->>User: Tampilkan Balasan Akhir di Terminal
```

---

## 7. Database Schema

SQLite digunakan untuk mencatat riwayat memori (konteks) dan log eksekusi tools.

```mermaid
erDiagram
    sessions {
        int id PK
        string session_name
        datetime created_at
    }

    chat_histories {
        int id PK
        int session_id FK
        string role "user / ai / system"
        text message
        datetime timestamp
    }

    tool_logs {
        int id PK
        int chat_id FK
        string tool_name
        text input_data
        text output_data
        string status "success / error"
        datetime executed_at
    }

    sessions ||--o{ chat_histories : "has"
    chat_histories ||--o{ tool_logs : "triggers"
```

| Tabel | Deskripsi |
|---|---|
| `sessions` | Menyimpan data sesi obrolan agar percakapan bisa dilanjutkan di lain waktu. |
| `chat_histories` | Mencatat riwayat pesan antara User, AI, dan System untuk menjaga memori konteks AI. |
| `tool_logs` | Mencatat kapan AI memanggil tool, parameter, hasil, dan status (success/error) untuk debugging. |

---

## 8. Error Handling & Safety

| Skenario | Penanganan |
|---|---|
| Cloud LLM API timeout / error | Tampilkan pesan error, retry otomatis 1x, lalu fallback ke notifikasi manual |
| Tool gagal dieksekusi | Log error ke `tool_logs`, AI menyampaikan kegagalan ke user secara natural |
| File delete tanpa konfirmasi | **Blokir** — selalu minta `(y/n)` sebelum eksekusi delete |
| Akses file di luar `workspace/` | **Blokir** — path di-sanitize, hanya izinkan operasi di dalam direktori workspace |
| Web scraping gagal (timeout/block) | Skip URL tersebut, lanjut ke URL berikutnya dari hasil search |

---

## 9. Design & Technical Constraints

- **Bahasa**: Python 3.10+
- **Workspace Path**: Semua operasi file dibatasi dalam folder `./workspace/` (sandboxed).
- **API Key**: Disimpan di file `.env`, tidak di-hardcode.
- **Typography (jika porting ke TUI/Web)**:
  - Mono: `JetBrains Mono` — untuk log eksekusi dan code blocks
  - Sans: `Geist Mono, ui-monospace` — untuk teks biasa

---

## 10. Milestones

| Versi | Scope |
|---|---|
| **v0.1** | CLI dasar berjalan + koneksi ke Cloud LLM API + System Prompt konfigurabel |
| **v0.2** | Session memory dengan SQLite + riwayat percakapan tersimpan |
| **v0.3** | Tool: Workspace File Manager (CRUD dengan sandbox & konfirmasi delete) |
| **v0.4** | Tool: Web Search (DuckDuckGo) + Web Scraper (BeautifulSoup) |
| **v0.5** | Tool: System Resource Monitor (`psutil`) |
| **v1.0** | Integrasi penuh semua tools + tool logging + error handling lengkap |