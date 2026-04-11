import json
from datetime import datetime
import google.genai as genai
from config import GEMINI_API_KEY, GEMINI_MODEL, MAX_BUDGET_SHIFT_PCT
from tools.google_ads_mock import GoogleAdsMock
from tools.meta_ads_mock import MetaAdsMock
from tools.audit_logger import AuditLogger
from schemas.models import ApprovalRequest, BudgetProposal, AuditEntry

class BudgetOptimizerAgent:
    def __init__(self):
        self.google_ads = GoogleAdsMock()
        self.meta_ads = MetaAdsMock()
        self.audit_logger = AuditLogger()
        self.client = genai.Client(api_key=GEMINI_API_KEY)
        print("[Optimizer] Ready — HITL mode active")

    def analyze_and_propose(self, campaigns: list) -> ApprovalRequest:
        campaign_data = "\n".join([
            f"ID: {c.id} | Platform: {c.platform} | Name: {c.name} | Budget: {c.daily_budget} | "
            f"Spend: {c.spend_yesterday} | Rev: {c.revenue_yesterday} | ROAS: {c.roas:.2f} | Status: {c.status}" 
            for c in campaigns
        ])
        
        prompt = f"""
Role: senior paid media strategist
Rules:
- Never shift more than {MAX_BUDGET_SHIFT_PCT}% of any budget
- Never pause unless ROAS < 1.2
- Redistribute from underperformers to top performers
- Total budget must stay within 10% of current total
- Skip campaigns that need no change

Return ONLY a valid JSON array of BudgetProposal objects. No markdown fences.
Each object must have: campaign_id, campaign_name, platform, current_budget, proposed_budget, change_amount, change_pct, action (increase / decrease / pause / keep), reasoning, confidence (high / medium / low).

Campaign Data:
{campaign_data}
"""
        response = self.client.models.generate_content(model=GEMINI_MODEL, contents=prompt)
        text = response.text.strip()
        if text.startswith("```json"):
            text = text[7:]
        if text.startswith("```"):
            text = text[3:]
        if text.endswith("```"):
            text = text[:-3]
        text = text.strip()
        
        try:
            proposals_data = json.loads(text)
        except json.JSONDecodeError:
            proposals_data = []
            
        proposals = []
        for p in proposals_data:
            proposal = BudgetProposal(**p)
            proposals.append(proposal)

        total_current_budget = sum(p.current_budget for p in proposals)
        total_proposed_budget = sum(p.proposed_budget for p in proposals)
        total_change = sum(p.change_amount for p in proposals)
        
        abs_change = abs(total_change)
        if abs_change < 500:
            risk_level = "low"
        elif 500 <= abs_change <= 2000:
            risk_level = "medium"
        else:
            risk_level = "high"

        summary_prompt = f"""
Role: senior paid media strategist
Based on these proposed budget changes, write a plain-English analyst summary (one paragraph) explaining the overall strategy:

Proposals:
{json.dumps([p.dict() for p in proposals])}
"""
        summary_response = self.client.models.generate_content(model=GEMINI_MODEL, contents=summary_prompt)
        analyst_summary = summary_response.text.strip()
        
        request_obj = ApprovalRequest(
            proposals=proposals,
            total_current_budget=total_current_budget,
            total_proposed_budget=total_proposed_budget,
            total_change=total_change,
            analyst_summary=analyst_summary,
            risk_level=risk_level,
            approved=False,
            approved_at="",
            rejected_proposals=[]
        )
        
        print(f"[Optimizer] {len(proposals)} proposals ready — awaiting approval")
        return request_obj

    def execute_approved(self, request: ApprovalRequest) -> list:
        if not request.approved:
            raise PermissionError("ApprovalRequest is not approved.")
            
        executed_entries = []
        for proposal in request.proposals:
            if proposal.campaign_id not in request.rejected_proposals:
                tool = self._get_tool_for_platform(proposal.platform)
                if tool:
                    success = tool.update_budget(proposal.campaign_id, proposal.proposed_budget)
                    if success:
                        entry = AuditEntry(
                            timestamp=datetime.now().isoformat(),
                            action=proposal.action,
                            campaign_id=proposal.campaign_id,
                            campaign_name=proposal.campaign_name,
                            platform=proposal.platform,
                            old_value=proposal.current_budget,
                            new_value=proposal.proposed_budget,
                            reasoning=proposal.reasoning,
                            approved_by="human",
                            outcome="executed"
                        )
                        self.audit_logger.log(entry)
                        executed_entries.append(entry)
                        
        print(f"[Optimizer] Executed {len(executed_entries)} approved changes")
        return executed_entries

    def _get_tool_for_platform(self, platform: str):
        if platform == "Google":
            return self.google_ads
        elif platform == "Meta":
            return self.meta_ads
        return None
