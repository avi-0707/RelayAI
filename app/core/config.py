import os
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List, Optional

class Settings(BaseSettings):
    PROJECT_NAME: str = "RelayAI Backend API"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"

    DATABASE_URL: str = os.getenv(
        "DATABASE_URL", 
        "postgresql+asyncpg://postgres:postgres@localhost:5432/relayai"
    )
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")

    # Admin RC1 Security
    ADMIN_EMAIL: str = os.getenv("ADMIN_EMAIL", "deabhirup68@gmail.com")
    ADMIN_PASSWORD: str = os.getenv("ADMIN_PASSWORD", "relayai_rc1_admin")

    # LiveKit AI Voice Subsystem Integration
    LIVEKIT_URL: Optional[str] = os.getenv("LIVEKIT_URL", "wss://livekit.relayai.internal")
    LIVEKIT_API_KEY: Optional[str] = os.getenv("LIVEKIT_API_KEY", "")
    LIVEKIT_API_SECRET: Optional[str] = os.getenv("LIVEKIT_API_SECRET", "")

    # Telephony & Provider Keys
    OPENAI_API_KEY: Optional[str] = os.getenv("OPENAI_API_KEY", "")
    DEEPGRAM_API_KEY: Optional[str] = os.getenv("DEEPGRAM_API_KEY", "")
    GROQ_API_KEY: Optional[str] = os.getenv("GROQ_API_KEY", "")
    VOBIZ_SIP_TRUNK_ID: Optional[str] = os.getenv("VOBIZ_SIP_TRUNK_ID", "")
    VOBIZ_SIP_DOMAIN: Optional[str] = os.getenv("VOBIZ_SIP_DOMAIN", "")

    # Vapi AI Integration (Fallback / Dual-Driver)
    VAPI_API_KEY: Optional[str] = os.getenv("VAPI_API_KEY", "0452fde9-460e-41af-b993-513f45aa1b77")
    VAPI_PUBLIC_KEY: Optional[str] = os.getenv("VAPI_PUBLIC_KEY", "64217592-524f-4adf-8e47-c21bc7315a48")
    VAPI_PHONE_NUMBER_ID: Optional[str] = os.getenv("VAPI_PHONE_NUMBER_ID", "")
    VAPI_ASSISTANT_ID: Optional[str] = os.getenv("VAPI_ASSISTANT_ID", "")

    CORS_ORIGINS: List[str] = [
        "http://localhost:5173",
        "http://localhost:3000",
        "http://127.0.0.1:5173"
    ]

    model_config = SettingsConfigDict(case_sensitive=True, env_file=".env")

settings = Settings()
