import os
from dotenv import load_dotenv

# Load .env file
load_dotenv()

class Settings:
    # AI API (OpenAI-compatible)
    API_KEY: str = os.getenv("API_KEY", "")
    API_BASE_URL: str = os.getenv("API_BASE_URL", "https://api.openai.com/v1")
    AI_MODEL: str = os.getenv("AI_MODEL", "gemini-2.5-pro-preview-06-05")
    
    # Step-specific models (fallback to AI_MODEL if not set)
    AI_MODEL_ANALYZE: str = os.getenv("AI_MODEL_ANALYZE", AI_MODEL)
    AI_MODEL_EXPAND: str = os.getenv("AI_MODEL_EXPAND", AI_MODEL)
    AI_MODEL_GENERATE: str = os.getenv("AI_MODEL_GENERATE", AI_MODEL)
    AI_MODEL_IMAGE: str = os.getenv("AI_MODEL_IMAGE", "dall-e-3")
    AI_TIMEOUT: int = int(os.getenv("AI_TIMEOUT", "300"))

    # Backend
    BACKEND_HOST: str = os.getenv("BACKEND_HOST", "0.0.0.0")
    BACKEND_PORT: int = int(os.getenv("BACKEND_PORT", "8000"))
    BASE_URL: str = os.getenv("BASE_URL", "http://localhost:8000")

    # Storage
    UPLOAD_DIR: str = os.getenv("UPLOAD_DIR", "./uploads")
    INVITATION_DIR: str = os.getenv("INVITATION_DIR", "./invitations")
    
    # Database
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./database.db")

    # Security
    SECRET_KEY: str = os.getenv("SECRET_KEY", "09d25e094faa6ca2556c818166b7a9563b93f7099f6f0f4caa6cf63b88e8d3e7")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    def __init__(self):
        # Validate critical config
        if not self.API_KEY:
            print("⚠️ WARNING: API_KEY is not set in .env")

        # Ensure directories exist
        os.makedirs(self.UPLOAD_DIR, exist_ok=True)
        os.makedirs(self.INVITATION_DIR, exist_ok=True)
        print(f"[Config] Loaded. Model: {self.AI_MODEL}, Base URL: {self.API_BASE_URL}")

# Global singleton
settings = Settings()
