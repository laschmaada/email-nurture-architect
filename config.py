import os
from dotenv import load_dotenv
load_dotenv()

GEMINI_API_KEY   = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL     = "gemini-2.5-flash"
GEMINI_MODEL_PRO = "gemini-2.5-flash"

ROAS_THRESHOLD         = 2.0
UNDERPERFORM_THRESHOLD = 1.5
MAX_BUDGET_SHIFT_PCT   = 30
AUDIT_LOG_PATH         = "logs/audit_log.json"
