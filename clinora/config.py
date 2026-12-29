from dataclasses import dataclass
from pathlib import Path
import os

ROOT = Path(__file__).resolve().parents[1]

@dataclass(frozen=True)
class Settings:
    mode: str = "mock"
    api_key: str = ""
    model: str = "gpt-4.1-mini"
    database: Path = ROOT / "data" / "clinora.sqlite"
    csv_path: Path = ROOT / "data" / "encounters.csv"
    knowledge_path: Path = ROOT / "knowledge"
    min_cohort: int = 10

    @classmethod
    def from_env(cls) -> "Settings":
        try:
            from dotenv import load_dotenv
            load_dotenv(ROOT / ".env")
        except ImportError:
            pass
        mode = os.getenv("CLINORA_MODE", "mock").lower().strip()
        if mode not in {"mock", "openai"}:
            raise ValueError("CLINORA_MODE must be mock or openai.")
        return cls(mode=mode, api_key=os.getenv("OPENAI_API_KEY", ""),
                   model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"))
