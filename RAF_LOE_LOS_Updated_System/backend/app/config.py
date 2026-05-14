from pydantic_settings import BaseSettings
from pathlib import Path

class Settings(BaseSettings):
    app_name: str = "RAF LOE & LOS Calculation and Reporting System"
    database_url: str = "sqlite:///./raf_loe_los.db"
    upload_dir: Path = Path("app/uploads")
    generated_dir: Path = Path("app/generated")
    learning_dir: Path = Path("app/learning_store")
    secret_key: str = "change-this-secret-in-production"
    enable_local_ai: bool = False
    ollama_url: str = "http://127.0.0.1:11434"
    ollama_model: str = "llama3.1:8b"

settings = Settings()
for d in [settings.upload_dir, settings.generated_dir, settings.learning_dir]:
    d.mkdir(parents=True, exist_ok=True)
