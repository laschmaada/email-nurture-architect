from pydantic import BaseModel, validator
from typing import List

class Campaign(BaseModel):
    id: str
    name: str
    platform: str
    daily_budget: float
    spend_yesterday: float
    revenue_yesterday: float
    roas: float = 0.0
    clicks: int
    impressions: int
    ctr: float = 0.0
    status: str

    @validator("roas", pre=True, always=True)
    def compute_roas(cls, v, values):
        spend = values.get("spend_yesterday", 0)
        revenue = values.get("revenue_yesterday", 0)
        return revenue / spend if spend > 0 else 0.0

    @validator("ctr", pre=True, always=True)
    def compute_ctr(cls, v, values):
        impressions = values.get("impressions", 0)
        clicks = values.get("clicks", 0)
        return clicks / impressions if impressions > 0 else 0.0

class BudgetProposal(BaseModel):
    campaign_id: str
    campaign_name: str
    platform: str
    current_budget: float
    proposed_budget: float
    change_amount: float
    change_pct: float
    action: str
    reasoning: str
    confidence: str

class ApprovalRequest(BaseModel):
    proposals: List[BudgetProposal]
    total_current_budget: float
    total_proposed_budget: float
    total_change: float
    analyst_summary: str
    risk_level: str
    approved: bool = False
    approved_at: str = ""
    rejected_proposals: List[str] = []

class AuditEntry(BaseModel):
    timestamp: str
    action: str
    campaign_id: str
    campaign_name: str
    platform: str
    old_value: float
    new_value: float
    reasoning: str
    approved_by: str = "human"
    outcome: str = "pending"

class DailyBriefing(BaseModel):
    date: str
    total_spend: float
    total_revenue: float
    overall_roas: float
    best_performer: str
    worst_performer: str
    campaigns: List[Campaign]
    key_insights: List[str]
    recommended_actions: List[str]
