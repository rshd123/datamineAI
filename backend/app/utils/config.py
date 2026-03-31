import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Settings:
    PROJECT_NAME: str = "AI Data Analyst API"
    CORS_ORIGINS: list[str] = ["*"]

    # Supabase / PostgreSQL connection URL
    URL_SUPABASE: str = os.getenv("URL_SUPABASE", "")

    # Groq API key (for LLM integration — add to .env when ready)
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")

    # Temp storage folder for uploaded CSV files
    UPLOAD_DIR: str = os.getenv("UPLOAD_DIR", "uploaded_datasets")

settings = Settings()
