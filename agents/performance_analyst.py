import google.genai as genai
from config import GEMINI_API_KEY, GEMINI_MODEL
from tools.google_ads_mock import GoogleAdsMock
from tools.meta_ads_mock import MetaAdsMock
from schemas.models import DailyBriefing, Campaign
from datetime import date

class PerformanceAnalystAgent:
    def __init__(self):
        self.google_ads = GoogleAdsMock()
        self.meta_ads = MetaAdsMock()
        self.client = genai.Client(api_key=GEMINI_API_KEY)
        print("[Analyst] Ready")

    def get_all_campaigns(self) -> list:
        return self.google_ads.get_campaigns() + self.meta_ads.get_campaigns()

    def run(self) -> DailyBriefing:
        campaigns = self.get_all_campaigns()
        
        total_spend = sum(c.spend_yesterday for c in campaigns)
        total_revenue = sum(c.revenue_yesterday for c in campaigns)
        overall_roas = total_revenue / total_spend if total_spend > 0 else 0.0
        
        if campaigns:
            best_performer = max(campaigns, key=lambda c: c.roas).name
            worst_performer = min(campaigns, key=lambda c: c.roas).name
        else:
            best_performer = "N/A"
            worst_performer = "N/A"

        campaign_data = "\n".join([
            f"- {c.platform} | {c.name} | Spend: {c.spend_yesterday} | Rev: {c.revenue_yesterday} | ROAS: {c.roas:.2f} | Status: {c.status}" 
            for c in campaigns
        ])

        prompt = f"""
Analyze the following paid media campaign performance data.

Campaigns:
{campaign_data}

Return exactly this format:

INSIGHTS:
- insight one
- insight two
- insight three

ACTIONS:
- action one
- action two
- action three
"""
        response = self.client.models.generate_content(model=GEMINI_MODEL, contents=prompt)
        text = response.text
        
        insights, actions = self._parse_insights_and_actions(text)
        
        briefing = DailyBriefing(
            date=date.today().isoformat(),
            total_spend=total_spend,
            total_revenue=total_revenue,
            overall_roas=overall_roas,
            best_performer=best_performer,
            worst_performer=worst_performer,
            campaigns=campaigns,
            key_insights=insights,
            recommended_actions=actions
        )
        
        print(f"[Analyst] Summary: Total Spend={total_spend}, Total Revenue={total_revenue}, Overall ROAS={overall_roas:.2f}")
        return briefing

    def _parse_insights_and_actions(self, text: str) -> tuple:
        insights = []
        actions = []
        try:
            if "INSIGHTS:" in text and "ACTIONS:" in text:
                parts = text.split("ACTIONS:")
                insights_part = parts[0].replace("INSIGHTS:", "").strip()
                actions_part = parts[1].strip()
                
                insights = [line.lstrip("- ").strip() for line in insights_part.split("\n") if line.strip()]
                actions = [line.lstrip("- ").strip() for line in actions_part.split("\n") if line.strip()]
        except Exception as e:
            print(f"Error parsing insights and actions: {e}")
        return insights, actions

if __name__ == "__main__":
    agent = PerformanceAnalystAgent()
    briefing = agent.run()
