from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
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
    flux_space: str = "black-forest-labs/FLUX.1-schnell"
    flux_ip_adapter_space: str = "InstantX/flux-IP-adapter"
    t2i_seed: int = 42
    t2i_width: int = 1024
    t2i_height: int = 1024
    backend_host: str = "0.0.0.0"
    backend_port: int = 8000
    demo_mode: bool = True
    log_level: str = "INFO"
    log_dir: Path = Path("./logs")
    database_url: str | None = None

settings = Settings()
