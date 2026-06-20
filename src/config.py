from dataclasses import dataclass
import os
from pathlib import Path

from dotenv import load_dotenv


load_dotenv()


@dataclass
class Settings:
    app_name: str = os.getenv("APP_NAME", "智能日常任务 Agent 助手")
    deepseek_api_key: str = os.getenv("DEEPSEEK_API_KEY", "")
    deepseek_base_url: str = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
    deepseek_model: str = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    ollama_base_url: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    memory_path: str = os.getenv("MEMORY_PATH", "data/memory.json")
    log_path: str = os.getenv("LOG_PATH", "data/traces.jsonl")
    sample_knowledge_path: str = os.getenv("KNOWLEDGE_PATH", "data/knowledge_base.json")

    @property
    def memory_file(self) -> Path:
        return Path(self.memory_path)


settings = Settings()
