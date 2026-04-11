"""Email Nurture Architect - Streamlit UI"""
import json
from datetime import datetime

import streamlit as st

from pipeline import run_pipeline
from tools.crm_mock import CRMMock

# Page config
st.set_page_config(
    page_title="Email Nurture Architect",
    layout="wide",
    page_icon="✉️"
)

# Dark theme CSS
st.markdown("""
<style>
    .stApp {
        background-color: #0d1117;
        color: #c9d1d9;
    }
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea {
        background-color: #21262d;
        color: #c9d1d9;
        border-color: #30363d;
    }
    .stButton > button {
        background-color: #238636;
        color: white;
        border: none;
    }
    .stButton > button:hover {
        background-color: #2ea043;
    }
    .stExpander {
        background-color: #161b22;
        border: 1px solid #30363d;
        border-radius: 8px;
    }
    .stExpander > div > div {
        background-color: #161b22 !important;
    }
    .stMarkdown {
        color: #c9d1d9;
    }
    .stInfo {
        background-color: #1f2937;
        color: #c9d1d9;
    }
    .stSuccess {
        background-color: #1c4428;
        color: #c9d1d9;
    }
    .stSelectbox > div > div {
        background-color: #21262d;
        color: #c9d1d9;
    }
    .stDataFrame {
        background-color: #161b22;
    }
    hr {
        border-color: #30363d;
    }
    .score-badge {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 12px;
        font-size: 0.85em;
        font-weight: bold;
    }
    .passed {
        background-color: #238636;
        color: white;
    }
    .failed {
        background-color: #da3633;
        color: white;
    }
    .open-high {
        background-color: #238636;
        color: white;
    }
    .open-medium {
        background-color: #9e8c3c;
        color: white;
    }
    .open-low {
        background-color: #da3633;
        color: white;
    }
</style>
""", unsafe_allow_html=True)

# Session state defaults
if "sequence_result" not in st.session_state:
    st.session_state.sequence_result = None
if "is_running" not in st.session_state:
    st.session_state.is_running = False
if "crm" not in st.session_state:
    st.session_state.crm = CRMMock()

# Title
st.title("✉️ Email Nurture Architect")
st.markdown("AI-powered email sequence builder with quality scoring")
st.markdown("---")

# Three tabs
tab_brief, tab_sequence, tab_crm = st.tabs(["✏️ Brief", "📧 Sequence", "👥 CRM Enrollment"])

# TAB 1 — Brief
with tab_brief:
    col_left, col_right = st.columns([1, 1])

    with col_left:
        st.subheader("Sequence Brief")

        segment_name = st.text_input(
            "Lead Segment Name",
            placeholder="e.g. Young Professionals",
            value="Young Professionals"
        )
        product = st.text_input(
            "Product/Service",
            placeholder="What you're offering",
            value="AI Insurance Dashboard"
        )
        goal = st.text_input(
            "Campaign Goal",
            placeholder="What you want to achieve",
            value="Drive free dashboard signups"
        )
        cta_url = st.text_input(
            "CTA URL",
            placeholder="https://...",
            value="https://yourdashboard.co.za/free"
        )
        extra_context = st.text_area(
            "Extra Context about segment",
            height=150,
            placeholder="Describe your audience, their fears, what triggered them to enter this funnel...",
            value="""South African adults aged 25-35 starting their careers.
They have basic insurance but don't understand their policies.
Key fear: discovering a coverage gap too late when they need to claim.
Differentiator: plain-language breakdown of any policy in minutes."""
        )

    with col_right:
        st.subheader("Sequence Structure")
        st.markdown("""
        <div style="background-color: #161b22; padding: 16px; border-radius: 8px; border: 1px solid #30363d;">
            <h4 style="color: #58a6ff; margin-top: 0;">5-Email Drip Sequence</h4>

            <div style="margin: 12px 0; padding: 12px; background-color: #0d1117; border-radius: 6px; border-left: 3px solid #238636;">
                <strong>Email 1 · Day 0</strong><br>
                <span style="color: #8b949e;">Awareness</span> — address the pain, no sell
            </div>

            <div style="margin: 12px 0; padding: 12px; background-color: #0d1117; border-radius: 6px; border-left: 3px solid #58a6ff;">
                <strong>Email 2 · Day 2</strong><br>
                <span style="color: #8b949e;">Education</span> — teach something valuable
            </div>

            <div style="margin: 12px 0; padding: 12px; background-color: #0d1117; border-radius: 6px; border-left: 3px solid #a371f7;">
                <strong>Email 3 · Day 4</strong><br>
                <span style="color: #8b949e;">Social Proof</span> — story or evidence
            </div>

            <div style="margin: 12px 0; padding: 12px; background-color: #0d1117; border-radius: 6px; border-left: 3px solid #d29922;">
                <strong>Email 4 · Day 7</strong><br>
                <span style="color: #8b949e;">Objection Handling</span> — tackle top objection
            </div>

            <div style="margin: 12px 0; padding: 12px; background-color: #0d1117; border-radius: 6px; border-left: 3px solid #da3633;">
                <strong>Email 5 · Day 10</strong><br>
                <span style="color: #8b949e;">Conversion</span> — clear offer, strong CTA
            </div>
        </div>
        """, unsafe_allow_html=True)

    # Build button (full width)
    st.markdown("---")
    if st.button("✉️ Build Nurture Sequence", type="primary", use_container_width=True):
        # Validate required fields
        if not segment_name or not product or not goal:
            st.error("Please fill in all required fields: Segment Name, Product, and Goal")
        else:
            st.session_state.is_running = True
            with st.spinner("Building persona → Designing sequence → Writing emails → Scoring & optimising..."):
                try:
                    result = run_pipeline(
                        segment_name=segment_name,
                        product=product,
                        goal=goal,
                        cta_url=cta_url,
                        extra_context=extra_context
                    )
                    st.session_state.sequence_result = result

                    # Count passed emails
                    passed_count = sum(1 for s in result.scores if s.passed)
                    st.success(f"✅ Sequence complete! {passed_count}/5 emails passed quality scoring.")
                except Exception as e:
                    st.error(f"Error building sequence: {str(e)}")
            st.session_state.is_running = False

# TAB 2 — Sequence
with tab_sequence:
    if st.session_state.sequence_result is None:
        st.info("👈 Go to the **Brief** tab and build a sequence first!")
    else:
        result = st.session_state.sequence_result

        # Top metrics row
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Segment", result.segment_name)
        with col2:
            st.metric("Total Emails", len(result.emails))
        with col3:
            all_passed = "Yes ✓" if result.all_passed else "No ⚠️"
            st.metric("All Passed", all_passed)
        with col4:
            st.metric("Rewrite Loops", result.total_rewrite_loops)

        st.markdown("---")

        # Persona Profile
        st.subheader("📋 Persona Profile")
        persona = result.persona

        col_left, col_right = st.columns(2)
        with col_left:
            st.markdown("**Pain Points:**")
            for pain in persona.pain_points:
                st.markdown(f"- {pain}")
            st.markdown("**Goals:**")
            for goal in persona.goals:
                st.markdown(f"- {goal}")

        with col_right:
            st.markdown("**Objections:**")
            for obj in persona.objections:
                st.markdown(f"- {obj}")
            st.markdown(f"**Preferred Tone:** {persona.preferred_tone}")
            st.markdown(f"**Awareness Level:** {persona.awareness_level}")
            st.markdown(f"**Trigger Event:** {persona.trigger_event}")

        st.markdown("---")

        # Email Sequence
        st.subheader("📧 Email Sequence")

        for email, score in zip(result.emails, result.scores):
            # Score badge
            if score.passed:
                score_badge = f'<span class="score-badge passed">✅ PASSED ({score.total_score}/100)</span>'
            else:
                score_badge = f'<span class="score-badge failed">⚠️ NEEDS WORK ({score.total_score}/100)</span>'

            # Open rate badge
            if score.predicted_open_rate == "high":
                open_badge = '<span class="score-badge open-high">🟢 High Open Rate</span>'
            elif score.predicted_open_rate == "medium":
                open_badge = '<span class="score-badge open-medium">🟡 Medium Open Rate</span>'
            else:
                open_badge = '<span class="score-badge open-low">🔴 Low Open Rate</span>'

            expander_label = f"Email {email.email_number} · Day {email.send_day} · {email.subject}"

            with st.expander(expander_label):
                # Badges
                st.markdown(f"{score_badge} {open_badge}", unsafe_allow_html=True)

                # A/B subject line
                st.markdown(f"**A/B Variant:** {email.subject_alt}")
                st.markdown("---")

                col_email, col_score = st.columns([2, 1])

                with col_email:
                    st.markdown("### Email Body")
                    st.markdown(f"*{email.preview_text}*")
                    st.markdown("---")
                    st.markdown(email.body)
                    st.markdown("---")
                    st.markdown(f"**CTA:** [{email.cta_text}]({email.cta_url})")
                    st.caption(f"Word count: {email.word_count}")

                    # Download button for single email
                    email_txt = f"""Subject: {email.subject}
Preview: {email.preview_text}
A/B Variant: {email.subject_alt}

{email.body}

CTA: {email.cta_text}
URL: {email.cta_url}
"""
                    st.download_button(
                        label="📥 Download as .txt",
                        data=email_txt,
                        file_name=f"email_{email.email_number}.txt",
                        mime="text/plain",
                        key=f"dl_email_{email.email_number}"
                    )

                with col_score:
                    st.markdown("### Scorecard")
                    st.markdown(f"**Subject Line:** {score.subject_score}/25")
                    st.progress(score.subject_score / 25)
                    st.caption("Compelling, curiosity-driven, under 50 chars")

                    st.markdown(f"**Personalization:** {score.personalization_score}/25")
                    st.progress(score.personalization_score / 25)
                    st.caption("Reader feels it was written for them")

                    st.markdown(f"**Value Clarity:** {score.value_score}/25")
                    st.progress(score.value_score / 25)
                    st.caption("Clear what value reader gets")

                    st.markdown(f"**CTA Strength:** {score.cta_score}/25")
                    st.progress(score.cta_score / 25)
                    st.caption("Single clear action, low friction")

                    st.markdown("---")
                    st.markdown("**Feedback:**")
                    st.info(score.feedback)

                    if score.priority_fixes:
                        st.markdown("**Priority Fixes:**")
                        for fix in score.priority_fixes:
                            st.markdown(f"- {fix}")

# TAB 3 — CRM Enrollment
with tab_crm:
    if st.session_state.sequence_result is None:
        st.info("👈 Go to the **Brief** tab and build a sequence first!")
    else:
        st.subheader("👥 CRM Enrollment")

        # Get enrollment report
        report = st.session_state.crm.get_enrollment_report()

        # Enrollment metrics
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Contacts", report["total_contacts"])
        with col2:
            st.metric("Enrolled", report["enrolled"])
        with col3:
            st.metric("Not Enrolled", report["not_enrolled"])

        # By segment breakdown
        if report["by_segment"]:
            st.markdown("**By Segment:**")
            for segment, count in report["by_segment"].items():
                st.markdown(f"- {segment}: {count} enrolled")

        st.markdown("---")

        # Contacts table
        st.subheader("📊 Contacts")
        contacts = st.session_state.crm.get_all_contacts()
        contact_data = []
        for c in contacts:
            contact_data.append({
                "Name": c.name,
                "Email": c.email,
                "Segment": c.segment,
                "Enrolled": "✓" if c.enrolled_in_sequence else "—",
                "Enrolled At": c.enrolled_at if c.enrolled_at else "—"
            })

        st.dataframe(contact_data, use_container_width=True)

        st.markdown("---")

        # Enroll additional segments
        st.subheader("📤 Enroll Additional Segments")

        # Get available segments
        all_segments = list(set(c.segment for c in contacts))

        col_select, col_button = st.columns([2, 1])
        with col_select:
            selected_segment = st.selectbox("Select segment to enroll", all_segments)
        with col_button:
            st.markdown("<br>", unsafe_allow_html=True)  # Spacing
            if st.button("🚀 Enroll Segment", type="primary"):
                product_name = st.session_state.sequence_result.product
                count = st.session_state.crm.enroll_segment(selected_segment, product_name)
                st.success(f"Enrolled {count} contacts from {selected_segment}")
                st.rerun()

        st.markdown("---")

        # Download full sequence JSON
        st.subheader("💾 Export")
        if st.session_state.sequence_result:
            sequence_json = st.session_state.sequence_result.json(indent=2)
            timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
            st.download_button(
                label="📥 Download Full Sequence (JSON)",
                data=sequence_json,
                file_name=f"sequence_full_{timestamp}.json",
                mime="application/json",
                use_container_width=True
            )
