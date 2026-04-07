import requests
from bs4 import BeautifulSoup
from ddgs import DDGS
from langchain.tools import tool
from agent.memory import save_tool_log


@tool
def web_search(query: str) -> str:
    """
    Cari informasi terbaru dari internet.
    Gunakan tool ini jika user bertanya tentang kejadian terkini, data real-time,
    atau informasi yang mungkin sudah berubah sejak training data LLM.
    """
    try:
        results = []
        with DDGS() as ddgs:
            for r in ddgs.text(query, max_results=5):
                results.append({
                    "title": r.get("title", ""),
                    "url": r.get("href", ""),
                    "snippet": r.get("body", ""),
                })

        if not results:
            return "Tidak ditemukan hasil pencarian untuk query tersebut."

        formatted = f"Hasil pencarian untuk: '{query}'\n\n"
        for i, r in enumerate(results, 1):
            formatted += f"{i}. [{r['title']}]\n   URL: {r['url']}\n   {r['snippet']}\n\n"

        save_tool_log(None, "web_search", query, f"Ditemukan {len(results)} hasil")
        return formatted.strip()
    except Exception as e:
        save_tool_log(None, "web_search", query, str(e), "error")
        return f"Error melakukan pencarian: {e}"


@tool
def scrape_url(url: str) -> str:
    """
    Buka dan ambil isi teks dari sebuah URL (web scraping).
    Gunakan setelah web_search untuk membaca detail konten dari salah satu hasil pencarian.
    Hanya mengambil konten teks utama, bukan gambar atau JavaScript.
    """
    try:
        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/124.0.0.0 Safari/537.36"
            )
        }

        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        # Hapus elemen yang tidak relevan
        for tag in soup(["script", "style", "nav", "footer", "header", "aside", "form"]):
            tag.decompose()

        # Ambil teks utama
        text = soup.get_text(separator="\n", strip=True)

        # Batasi panjang output agar tidak overflow context
        max_chars = 3000
        if len(text) > max_chars:
            text = text[:max_chars] + f"\n\n[... terpotong, total {len(text)} karakter]"

        result = f"=== Konten dari {url} ===\n{text}"
        save_tool_log(None, "scrape_url", url, f"Berhasil ({len(text)} karakter)")
        return result
    except Exception as e:
        save_tool_log(None, "scrape_url", url, str(e), "error")
        return f"Error membuka URL '{url}': {e}"
