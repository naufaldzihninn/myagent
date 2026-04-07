"""
Personal AI Agent — CLI Entry Point
"""
import os
import sys
from datetime import datetime
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.text import Text
from rich.rule import Rule
from rich.markdown import Markdown
from rich.live import Live
from rich.spinner import Spinner
from rich import print as rprint

from agent.core import build_agent_executor, format_history_for_langchain
from agent.memory import (
    init_db,
    get_or_create_session,
    list_sessions,
    save_message,
)

load_dotenv()

console = Console()
AGENT_NAME = os.getenv("AGENT_NAME", "Jarvis")
WORKSPACE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "workspace")


# ─── Helpers UI ─────────────────────────────────────────────────────────────

def print_banner():
    banner = f"""[bold cyan]
  ╔═══════════════════════════════════════╗
  ║        Personal AI Agent CLI          ║
  ║        Agent: [bold yellow]{AGENT_NAME:<26}[/bold yellow][bold cyan]║
  ╚═══════════════════════════════════════╝[/bold cyan]"""
    console.print(banner)
    console.print(f"[dim]  Workspace: {WORKSPACE_DIR}[/dim]\n")


def print_help():
    console.print(Panel(
        "[bold]Perintah khusus:[/bold]\n"
        "  [cyan]/help[/cyan]      - Tampilkan pesan ini\n"
        "  [cyan]/sessions[/cyan]  - Lihat daftar sesi tersimpan\n"
        "  [cyan]/switch[/cyan]    - Ganti sesi\n"
        "  [cyan]/clear[/cyan]     - Bersihkan layar\n"
        "  [cyan]/exit[/cyan]      - Keluar dari aplikasi",
        title="[bold yellow]Help[/bold yellow]",
        border_style="yellow",
    ))


def print_sessions():
    sessions = list_sessions()
    if not sessions:
        console.print("[dim]Belum ada sesi tersimpan.[/dim]")
        return
    console.print("\n[bold]Sesi tersimpan:[/bold]")
    for s in sessions:
        console.print(f"  [cyan]#{s['id']}[/cyan] [bold]{s['name']}[/bold] [dim]— dibuat {s['created_at']}[/dim]")
    console.print()


def pick_session() -> tuple[int, str]:
    """Tampilkan pilihan sesi atau buat sesi baru. Return (session_id, session_name)."""
    sessions = list_sessions()

    if sessions:
        console.print("\n[bold]Sesi yang tersedia:[/bold]")
        for s in sessions:
            console.print(f"  [cyan][{s['id']}][/cyan] {s['name']} [dim]({s['created_at']})[/dim]")
        console.print(f"  [cyan][N][/cyan] Buat sesi baru\n")

        choice = Prompt.ask("[bold]Pilih ID sesi atau tekan N untuk sesi baru[/bold]", default="N")

        if choice.strip().upper() != "N":
            try:
                chosen_id = int(choice)
                matched = next((s for s in sessions if s["id"] == chosen_id), None)
                if matched:
                    console.print(f"\n[green]✓ Melanjutkan sesi:[/green] [bold]{matched['name']}[/bold]\n")
                    return matched["id"], matched["name"]
                else:
                    console.print("[yellow]ID tidak ditemukan, membuat sesi baru.[/yellow]")
            except ValueError:
                console.print("[yellow]Input tidak valid, membuat sesi baru.[/yellow]")

    # Buat sesi baru
    default_name = f"sesi-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
    name = Prompt.ask("[bold]Nama sesi baru[/bold]", default=default_name)
    session_id = get_or_create_session(name)
    console.print(f"\n[green]✓ Sesi baru dibuat:[/green] [bold]{name}[/bold]\n")
    return session_id, name


def display_ai_response(response: str, session_id: int):
    """Tampilkan respons AI dengan formatting Rich dan simpan ke DB."""
    console.print(f"\n[bold cyan]{AGENT_NAME}[/bold cyan] [dim]→[/dim]")
    console.print(Markdown(response))
    console.print()
    save_message(session_id, "ai", response)


# ─── Main Loop ───────────────────────────────────────────────────────────────

def main():
    # Setup
    os.makedirs(WORKSPACE_DIR, exist_ok=True)
    init_db()
    print_banner()

    # Validasi env
    provider = os.getenv("LLM_PROVIDER", "gemini").lower()
    if provider == "gemini" and not os.getenv("GOOGLE_API_KEY"):
        console.print("[bold red]ERROR:[/bold red] GOOGLE_API_KEY belum diatur di file .env")
        sys.exit(1)
    elif provider == "openai" and not os.getenv("OPENAI_API_KEY"):
        console.print("[bold red]ERROR:[/bold red] OPENAI_API_KEY belum diatur di file .env")
        sys.exit(1)

    # Pilih sesi
    session_id, session_name = pick_session()
    console.print(Rule(f"[dim]Sesi: {session_name}[/dim]"))
    console.print("[dim]Ketik [bold]/help[/bold] untuk melihat perintah, atau langsung ketik perintah kamu.[/dim]\n")

    # Build agent
    try:
        with console.status("[bold cyan]Menginisialisasi agent...[/bold cyan]", spinner="dots"):
            agent_executor = build_agent_executor()
    except Exception as e:
        console.print(f"[bold red]Gagal membangun agent:[/bold red] {e}")
        sys.exit(1)

    # Chat loop
    from agent.memory import load_chat_history

    while True:
        try:
            user_input = Prompt.ask(f"\n[bold green]Kamu[/bold green]").strip()
        except (KeyboardInterrupt, EOFError):
            console.print("\n\n[dim]Sampai jumpa![/dim]")
            break

        if not user_input:
            continue

        # Perintah khusus
        if user_input.lower() == "/exit":
            console.print("\n[dim]Sampai jumpa![/dim]")
            break
        elif user_input.lower() == "/help":
            print_help()
            continue
        elif user_input.lower() == "/sessions":
            print_sessions()
            continue
        elif user_input.lower() == "/clear":
            console.clear()
            print_banner()
            continue
        elif user_input.lower() == "/switch":
            session_id, session_name = pick_session()
            console.print(Rule(f"[dim]Sesi: {session_name}[/dim]"))
            continue

        # Simpan pesan user
        save_message(session_id, "user", user_input)

        # Ambil riwayat chat untuk context
        history = load_chat_history(session_id, limit=20)
        chat_history = format_history_for_langchain(history)

        # Jalankan agent dengan spinner
        console.print()
        response_text = ""
        try:
            with console.status(f"[bold cyan]{AGENT_NAME} sedang berpikir...[/bold cyan]", spinner="dots2"):
                result = agent_executor.invoke({
                    "input": user_input,
                    "chat_history": chat_history,
                })
            response_text = result.get("output", "Maaf, tidak ada respons.")
        except KeyboardInterrupt:
            console.print("\n[yellow]Dibatalkan.[/yellow]")
            continue
        except Exception as e:
            response_text = f"Terjadi error: {e}"
            console.print(f"[bold red]Error:[/bold red] {e}")

        display_ai_response(response_text, session_id)


if __name__ == "__main__":
    main()
