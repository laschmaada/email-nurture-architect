from schemas.models import Campaign

class GoogleAdsMock:
    def __init__(self):
        self.campaigns = [
            Campaign(id="g001", name="Brand Search — Insurance",
                platform="Google", daily_budget=1500.0,
                spend_yesterday=1480.0, revenue_yesterday=6200.0,
                clicks=342, impressions=4200, status="active"),
            Campaign(id="g002", name="Coverage Gap Keywords",
                platform="Google", daily_budget=2000.0,
                spend_yesterday=1950.0, revenue_yesterday=2800.0,
                clicks=280, impressions=6800, status="underperforming"),
            Campaign(id="g003", name="Competitor Conquesting",
                platform="Google", daily_budget=800.0,
                spend_yesterday=790.0, revenue_yesterday=3600.0,
                clicks=198, impressions=3100, status="active"),
            Campaign(id="g004", name="Remarketing — Policy Lapse",
                platform="Google", daily_budget=600.0,
                spend_yesterday=420.0, revenue_yesterday=980.0,
                clicks=89, impressions=2200, status="underperforming"),
        ]
        print("[Google Ads] Mock connected — 4 campaigns loaded")

    def get_campaigns(self) -> list:
        return self.campaigns

    def get_campaign(self, campaign_id: str):
        return next((c for c in self.campaigns if c.id == campaign_id), None)

    def update_budget(self, campaign_id: str, new_budget: float) -> bool:
        campaign = self.get_campaign(campaign_id)
        if campaign:
            old = campaign.daily_budget
            campaign.daily_budget = new_budget
            print(f"[Google Ads] {campaign.name}: R{old} → R{new_budget}")
            return True
        return False
