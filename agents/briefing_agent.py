import os
from datetime import datetime
import google.genai as genai
from config import GEMINI_API_KEY, GEMINI_MODEL
from schemas.models import DailyBriefing, ApprovalRequest

class BriefingAgent:
    def __init__(self):
        self.client = genai.Client(api_key=GEMINI_API_KEY)
        print("[Briefing] Ready")

    def generate(self, briefing: DailyBriefing, request: ApprovalRequest, audit_entries: list) -> str:
        prompt = f"""
Write a daily marketing briefing report in markdown format with these exact sections:

# Daily Paid Media Briefing — {briefing.date}

## Performance Overview
(key numbers: spend, revenue, ROAS)

## What The AI Did
(explain every budget change made in plain English)

## What Needs Your Attention
(anything requiring human review)

## Tomorrow's Focus
(one clear priority for tomorrow)

Context Data:
Briefing details: spend={briefing.total_spend}, revenue={briefing.total_revenue}, roas={briefing.overall_roas:.2f}
Total implemented changes: {len(audit_entries)}
Proposals summary: {request.analyst_summary}
Executed Changes: {[e.dict() for e in audit_entries]}
"""
        response = self.client.models.generate_content(model=GEMINI_MODEL, contents=prompt)
        return response.text.strip()

    def save(self, briefing_text: str) -> str:
        date_str = datetime.now().strftime("%Y%m%d")
        os.makedirs("output", exist_ok=True)
        path = f"output/briefing_{date_str}.md"
        with open(path, "w", encoding="utf-8") as f:
            f.write(briefing_text)
        print(f"[Briefing] Saved to {path}")
        return path
