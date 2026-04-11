import os, json
from datetime import datetime
from schemas.models import AuditEntry
from config import AUDIT_LOG_PATH

class AuditLogger:
    def __init__(self, log_path: str = AUDIT_LOG_PATH):
        os.makedirs(os.path.dirname(log_path), exist_ok=True)
        self.log_path = log_path
        self.entries = []
        if os.path.exists(log_path):
            with open(log_path, "r") as f:
                self.entries = json.load(f)
        print(f"[Audit] Logger ready — {len(self.entries)} existing entries")

    def log(self, entry: AuditEntry) -> None:
        self.entries.append(entry.dict())
        with open(self.log_path, "w") as f:
            json.dump(self.entries, f, indent=2, default=str)
        print(f"[Audit] Logged: {entry.action} on {entry.campaign_name}")

    def get_recent(self, n: int = 10) -> list:
        return self.entries[-n:]

    def get_by_campaign(self, campaign_id: str) -> list:
        return [e for e in self.entries if e.get("campaign_id") == campaign_id]

    def get_summary(self) -> dict:
        return {
            "total_entries": len(self.entries),
            "total_budget_increased": sum(
                e.get("new_value", 0) - e.get("old_value", 0)
                for e in self.entries if e.get("action") == "increase"
            ),
            "total_budget_decreased": sum(
                e.get("old_value", 0) - e.get("new_value", 0)
                for e in self.entries if e.get("action") == "decrease"
            ),
            "total_paused": sum(
                1 for e in self.entries if e.get("action") == "pause"
            ),
            "platforms": {
                "Google": sum(1 for e in self.entries if e.get("platform") == "Google"),
                "Meta": sum(1 for e in self.entries if e.get("platform") == "Meta"),
            }
        }

    def clear(self) -> None:
        self.entries = []
        with open(self.log_path, "w") as f:
            json.dump([], f)
        print("[Audit] Log cleared")
