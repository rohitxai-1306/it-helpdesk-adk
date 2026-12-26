import os

from dotenv import load_dotenv

from google.genai import types


# Load the environment variables from the .env file.
load_dotenv()


# Application namespace for ADK sessions.
APP_NAME = "helpdesk"


# Read Gemini model from environment.
MODEL = os.getenv("GEMINI_MODEL", "gemini-flash-latest")


# SQLite connection URL.
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///desk.db")


# Configure Gemini generation behavior.
MODEL_CONFIG = types.GenerateContentConfig(

    # Controls sampling randomness.
    temperature=float(os.getenv("TEMPERATURE", "1.0")),

    # Limits generation token usage.
    max_output_tokens=int(os.getenv("MAX_OUTPUT_TOKENS", "2048")),

    # Request one generated candidate.
    candidate_count=1,
)
