import streamlit as st
import pandas as pd
from datetime import datetime
import json
import os

from agents.performance_analyst import PerformanceAnalystAgent
from agents.budget_optimizer import BudgetOptimizerAgent
from tools.audit_logger import AuditLogger
from config import AUDIT_LOG_PATH

st.set_page_config(page_title="Paid Media Optimizer", layout="wide", page_icon="📈")

st.markdown("""
<style>
    body {
        background-color: #0f0f0f;
        color: #f0f0f0;
    }
    .stApp {
        background-color: #0f0f0f;
    }
    .css-1d391kg {
        background-color: #1a1a2e;
    }
    .stButton>button {
        background-color: #00f5c4;
        color: #0f0f0f;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

if "briefing" not in st.session_state:
    st.session_state.briefing = None
if "approval_request" not in st.session_state:
    st.session_state.approval_request = None
if "audit_entries" not in st.session_state:
    st.session_state.audit_entries = []
if "step" not in st.session_state:
    st.session_state.step = 0

tabs = st.tabs(["📊 Dashboard", "💡 Proposals", "✅ Approval", "📋 Audit Log"])

with tabs[0]:
    if st.button("▶ Run Daily Analysis", use_container_width=True):
        with st.spinner("Analyzing performance..."):
            analyst = PerformanceAnalystAgent()
            briefing = analyst.run()
            st.session_state.briefing = briefing
            
            optimizer = BudgetOptimizerAgent()
            request = optimizer.analyze_and_propose(briefing.campaigns)
            st.session_state.approval_request = request
            st.session_state.step = 2
            st.success("Analysis complete — review proposals in 💡 tab")
            
    if st.session_state.briefing:
        b = st.session_state.briefing
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Spend (R)", f"R{b.total_spend:,.2f}")
        col2.metric("Total Revenue (R)", f"R{b.total_revenue:,.2f}")
        col3.metric("Overall ROAS", f"{b.overall_roas:.2f}")
        col4.metric("Campaigns Tracked", len(b.campaigns))
        
        st.subheader("Campaign Performance Table")
        data = [[c.platform, c.name, c.daily_budget, c.spend_yesterday, c.revenue_yesterday, round(c.roas, 2), c.status] for c in b.campaigns]
        df = pd.DataFrame(data, columns=["Platform", "Name", "Budget (R)", "Spend (R)", "Revenue (R)", "ROAS", "Status"])
        st.dataframe(df, use_container_width=True)
        
        st.subheader("Key Insights")
        for i in b.key_insights:
            st.markdown(f"- {i}")
            
        st.subheader("Recommended Actions")
        for idx, a in enumerate(b.recommended_actions, 1):
            st.markdown(f"{idx}. {a}")

with tabs[1]:
    if st.session_state.step < 2:
        st.info("Run analysis in the Dashboard tab first.")
    else:
        req = st.session_state.approval_request
        risk_color = "🟢" if req.risk_level == "low" else "🟡" if req.risk_level == "medium" else "🔴"
        st.markdown(f"### Risk Level: {risk_color} {req.risk_level.title()}")
        st.subheader("Budget Change Proposals")
        
        for p in req.proposals:
            with st.container():
                st.markdown(f"**[{p.platform}] {p.campaign_name}**")
                color = "green" if p.action == "increase" else "orange" if p.action == "decrease" else "red" if p.action == "pause" else "grey"
                st.markdown(f"<span style='color:{color}'>**{p.action.upper()}**</span>", unsafe_allow_html=True)
                st.write(f"R{p.current_budget:,.2f} → R{p.proposed_budget:,.2f} ({p.change_amount:+,.2f} | {p.change_pct}%)")
                st.markdown(f"*{p.reasoning}*")
                st.caption(f"Confidence: {p.confidence}")
                st.markdown("---")
                
        st.write(f"**Current total:** R{req.total_current_budget:,.2f} | **Proposed total:** R{req.total_proposed_budget:,.2f} | **Difference:** R{req.total_change:+,.2f}")

with tabs[2]:
    if st.session_state.step < 2:
        st.info("Run analysis in the Dashboard tab first to generate proposals.")
    else:
        req = st.session_state.approval_request
        st.warning("Human approval required before any changes execute")
        st.markdown(req.analyst_summary)
        
        st.subheader("Select proposals to approve:")
        proposal_checks = {}
        for p in req.proposals:
            label = f"{p.campaign_name} — {p.action} R{p.change_amount:+.0f}"
            proposal_checks[p.campaign_id] = st.checkbox(label, value=True, key=f"chk_{p.campaign_id}")
            
        col1, col2 = st.columns(2)
        if col1.button("✅ APPROVE SELECTED"):
            rejected = [pid for pid, is_checked in proposal_checks.items() if not is_checked]
            req.rejected_proposals = rejected
            req.approved = True
            
            optimizer = BudgetOptimizerAgent()
            try:
                entries = optimizer.execute_approved(req)
                st.session_state.audit_entries = entries
                st.session_state.step = 3
                st.success(f"Executed {len(entries)} budget changes")
                st.balloons()
            except Exception as e:
                st.error(f"Execution failed: {e}")
                
        if col2.button("❌ REJECT ALL"):
            st.warning("All changes rejected — no budgets modified")
            st.session_state.step = 0

with tabs[3]:
    logger = AuditLogger()
    st.subheader("Decision Audit Trail")
    
    summary = logger.get_summary()
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Logged", summary["total_entries"])
    col2.metric("Total Increased (R)", f"R{summary['total_budget_increased']:,.2f}")
    col3.metric("Total Decreased (R)", f"R{summary['total_budget_decreased']:,.2f}")
    col4.metric("Total Paused", summary["total_paused"])
    
    entries = logger.entries
    if entries:
        df_log = pd.DataFrame(entries)
        if not df_log.empty:
            cols = ["timestamp", "action", "campaign_name", "platform", "old_value", "new_value"]
            st.dataframe(df_log[cols], use_container_width=True)
            
            json_str = json.dumps(entries, indent=2)
            st.download_button("Download Audit Log JSON", data=json_str, file_name="audit_log.json", mime="application/json")
            
            st.subheader("Recent Decisions")
            for e in reversed(logger.get_recent(5)):
                with st.expander(f"{e['timestamp']} - {e['action'].upper()} - {e['campaign_name']}"):
                    st.write(f"**Platform:** {e['platform']}")
                    st.write(f"**Budget Change:** R{e['old_value']} → R{e['new_value']}")
                    st.write(f"**Reasoning:** {e['reasoning']}")
    else:
        st.info("No audit entries found.")
