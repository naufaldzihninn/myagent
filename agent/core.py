import os
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langgraph.prebuilt import create_react_agent
from agent.tools import ALL_TOOLS
from agent.memory import load_chat_history

load_dotenv()

SYSTEM_PROMPT_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "config", "system_prompt.txt"
)


def _load_system_prompt() -> str:
    """Baca system prompt dari file config."""
    try:
        with open(SYSTEM_PROMPT_PATH, "r", encoding="utf-8") as f:
            return f.read().strip()
    except FileNotFoundError:
        return "Kamu adalah asisten AI yang membantu."


def _build_llm():
    """Inisialisasi LLM berdasarkan provider yang dipilih di .env."""
    provider = os.getenv("LLM_PROVIDER", "gemini").lower()
    model = os.getenv("LLM_MODEL", "gemini-2.0-flash")

    if provider == "gemini":
        from langchain_google_genai import ChatGoogleGenerativeAI
        return ChatGoogleGenerativeAI(
            model=model,
            google_api_key=os.getenv("GOOGLE_API_KEY"),
            temperature=0.7,
        )
    elif provider == "openai":
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(
            model=model,
            api_key=os.getenv("OPENAI_API_KEY"),
            temperature=0.7,
        )
    elif provider == "openrouter":
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(
            model=model,
            api_key=os.getenv("OPENROUTER_API_KEY"),
            base_url="https://openrouter.ai/api/v1",
            temperature=0.7,
            default_headers={
                "HTTP-Referer": "https://localhost",
                "X-Title": "Local Personal Agent"
            }
        )
    else:
        raise ValueError(f"LLM_PROVIDER tidak dikenal: '{provider}'. Pilih 'gemini', 'openai', atau 'openrouter'.")


class AgentExecutorWrapper:
    """Wrapper untuk menyesuaikan API langgraph layaknya AgentExecutor."""
    def __init__(self, agent, system_prompt: str):
        self.agent = agent
        self.system_prompt = system_prompt

    def invoke(self, inputs: dict) -> dict:
        # Selalu tambahkan system prompt di urutan pertama
        messages = [SystemMessage(content=self.system_prompt)]
        messages.extend(inputs.get("chat_history", []))
        
        if "input" in inputs:
            messages.append(HumanMessage(content=inputs["input"]))

        result_state = self.agent.invoke({"messages": messages})
        last_message = result_state["messages"][-1]
        
        return {"output": last_message.content if hasattr(last_message, "content") else str(last_message)}


def build_agent_executor() -> AgentExecutorWrapper:
    """Buat dan kembalikan Agent yang siap digunakan."""
    llm = _build_llm()
    system_prompt = _load_system_prompt()

    # Buat agent BAREBONE tanpa modifier agar menghindari Pydantic TypeErrors di versi langgraph tertentu 
    agent = create_react_agent(llm, tools=ALL_TOOLS)

    return AgentExecutorWrapper(agent, system_prompt)


def format_history_for_langchain(history: list[dict]) -> list:
    """Konversi riwayat dari SQLite ke format LangChain messages."""
    messages = []
    for entry in history:
        if entry["role"] == "user":
            messages.append(HumanMessage(content=entry["message"]))
        elif entry["role"] == "ai":
            messages.append(AIMessage(content=entry["message"]))
    return messages

