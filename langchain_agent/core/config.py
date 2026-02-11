import os
from dotenv import load_dotenv, find_dotenv

# Load environment variables from .env file
load_dotenv(find_dotenv())

# Configuration class to centralize settings
class Config:
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
    MODEL_NAME = os.getenv("MODEL_NAME", "gpt-3.5-turbo")
    ENABLE_DEEP_THINK = os.getenv("ENABLE_DEEP_THINK", "false").lower() == "true"
    # Moonshot/Kimi specific: Temperature must be 1.0 for reasoning models
    TEMPERATURE = float(os.getenv("TEMPERATURE", "1.0")) if ENABLE_DEEP_THINK else float(os.getenv("TEMPERATURE", "0.7"))
    TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")

    @classmethod
    def validate(cls):
        if not cls.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY is not set in environment variables.")

# Validate config on import to fail early
# Config.validate() # Optional: call explicitly in main to avoid import errors during tests
