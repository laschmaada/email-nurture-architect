from schemas.models import Campaign

class MetaAdsMock:
    def __init__(self):
        self.campaigns = [
            Campaign(id="m001", name="Feed Ads — Policy Review",
                platform="Meta", daily_budget=1200.0,
                spend_yesterday=1180.0, revenue_yesterday=5400.0,
                clicks=520, impressions=18000, status="active"),
            Campaign(id="m002", name="Video — Coverage Gap Awareness",
                platform="Meta", daily_budget=900.0,
                spend_yesterday=880.0, revenue_yesterday=4100.0,
                clicks=410, impressions=22000, status="active"),
            Campaign(id="m003", name="Retargeting — Dashboard Visitors",
                platform="Meta", daily_budget=500.0,
                spend_yesterday=495.0, revenue_yesterday=680.0,
                clicks=95, impressions=4800, status="underperforming"),
            Campaign(id="m004", name="Lookalike — Policy Holders",
                platform="Meta", daily_budget=1800.0,
                spend_yesterday=1750.0, revenue_yesterday=9200.0,
                clicks=680, impressions=28000, status="active"),
        ]
        print("[Meta Ads] Mock connected — 4 campaigns loaded")

    def get_campaigns(self) -> list:
        return self.campaigns

    def get_campaign(self, campaign_id: str):
        return next((c for c in self.campaigns if c.id == campaign_id), None)

    def update_budget(self, campaign_id: str, new_budget: float) -> bool:
        campaign = self.get_campaign(campaign_id)
        if campaign:
            old = campaign.daily_budget
            campaign.daily_budget = new_budget
            print(f"[Meta Ads] {campaign.name}: R{old} → R{new_budget}")
            return True
        return False
