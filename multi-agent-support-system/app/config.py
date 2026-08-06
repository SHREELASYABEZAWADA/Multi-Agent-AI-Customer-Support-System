import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    LLM_MODEL: str = os.getenv("LLM_MODEL", "gpt-4o-mini")
    LLM_TEMPERATURE: float = float(os.getenv("LLM_TEMPERATURE", "0.3"))

    # Mock/external customer account API
    ACCOUNTS_API_BASE_URL: str = os.getenv("ACCOUNTS_API_BASE_URL", "https://mock-accounts.internal/api")
    ACCOUNTS_API_KEY: str = os.getenv("ACCOUNTS_API_KEY", "")

    # Ticketing
    AUTO_ESCALATE_PRIORITY: str = os.getenv("AUTO_ESCALATE_PRIORITY", "high")

    API_TITLE: str = "Multi-Agent AI Customer Support System"
    API_VERSION: str = "1.0.0"


settings = Settings()
