import os
from dotenv import load_dotenv
load_dotenv()

GEMINI_API_KEY   = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL     = "gemini-2.5-flash"
GEMINI_MODEL_PRO = "gemini-2.5-flash"

SEQUENCE_LENGTH       = 5
MIN_EMAIL_SCORE       = 75
MAX_REWRITE_LOOPS     = 3
DAYS_BETWEEN_EMAILS   = [0, 2, 4, 7, 10]
