# backend/config.py
from pydantic_settings import BaseSettings
from pathlib import Path


class Settings(BaseSettings):
    gemini_api_key: str = "placeholder"
    book_title: str = "peter_rabbit"
    output_dir: Path = Path("./backend/outputs")
    demo_data_dir: Path = Path("./demo_data")
    video_duration_seconds: int = 5
    tts_voice: str = "en-US-AriaNeural"
    tts_rate: str = "-15%"
    tts_pitch: str = "+5Hz"
    wan21_space: str = "Wan-AI/Wan2.1-I2V-14B-720P"
    cogvideox_space: str = "THUDM/CogVideoX-5B-Space"
    backend_host: str = "0.0.0.0"
    backend_port: int = 8000
    demo_mode: bool = True
    log_level: str = "INFO"
    log_dir: Path = Path("./logs")

    class Config:
        env_file = ".env"


settings = Settings()
