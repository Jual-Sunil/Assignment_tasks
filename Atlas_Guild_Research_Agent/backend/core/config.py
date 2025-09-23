import os
from dotenv import load_dotenv

load_dotenv()

class Settings():
    DB_URL = os.getenv("DB_URL","")
    COHERE_API_KEY = os.getenv("COHERE_API_KEY","")
    TAVILY_API_KEY = os.getenv("TAVILY_API_KEY","")

    MAX_SOURCES = 3
    MAX_CONTENT_LENGTH = 10000

settings = Settings()