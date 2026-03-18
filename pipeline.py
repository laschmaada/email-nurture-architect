from datetime import datetime
from agents.performance_analyst import PerformanceAnalystAgent
from agents.budget_optimizer import BudgetOptimizerAgent
from agents.briefing_agent import BriefingAgent

def run_optimizer():
    analyst = PerformanceAnalystAgent()
    briefing = analyst.run()
    
    print(f"Overall ROAS: {briefing.overall_roas:.2f}")
    print(f"Campaign Count: {len(briefing.campaigns)}")
    
    optimizer = BudgetOptimizerAgent()
    request = optimizer.analyze_and_propose(briefing.campaigns)
    
    for p in request.proposals:
        print(f"[PROPOSAL] {p.campaign_name} ({p.platform}): {p.action} "
              f"R{p.current_budget} → R{p.proposed_budget} | {p.reasoning}")
              
    print("=" * 60)
    print("HUMAN APPROVAL REQUIRED")
    print("=" * 60)
    print(request.analyst_summary)
    print("=" * 60)
    print(f"Risk Level: {request.risk_level}")
    print(f"Total budget change: R{request.total_change}")
    print("=" * 60)
    
    approval = input("Type APPROVE to execute or REJECT to cancel: ")
    
    if approval.strip().upper() == "APPROVE":
        request.approved = True
        request.approved_at = datetime.now().isoformat()
        audit_entries = optimizer.execute_approved(request)
        print("Changes executed successfully")
    else:
        print("Changes rejected — no budgets modified")
        audit_entries = []
        
    briefing_agent = BriefingAgent()
    briefing_text = briefing_agent.generate(briefing, request, audit_entries)
    
    briefing_agent.save(briefing_text)
    
    print(briefing_text[:500])
    
    return {
        "briefing": briefing,
        "request": request,
        "audit_entries": audit_entries
    }

if __name__ == "__main__":
    run_optimizer()
