"""Email Nurture Architect Pipeline - Orchestrates the full email sequence creation."""
import json
from datetime import datetime

from config import MAX_REWRITE_LOOPS
from schemas.models import NurtureSequence, EmailScore
from agents.persona_researcher import PersonaResearcherAgent
from agents.sequence_architect import SequenceArchitectAgent
from agents.email_writer import EmailWriterAgent
from agents.email_scorer import EmailScorerAgent
from tools.crm_mock import CRMMock


def run_pipeline(
    segment_name: str,
    product: str,
    goal: str,
    cta_url: str = "#",
    extra_context: str = ""
) -> NurtureSequence:
    """Run the full email nurture sequence pipeline.

    Args:
        segment_name: Target segment name
        product: Product name/description
        goal: Campaign goal
        cta_url: Call-to-action URL
        extra_context: Additional persona context

    Returns:
        NurtureSequence: Complete sequence with all data
    """
    print("\n" + "=" * 60)
    print("EMAIL NURTURE ARCHITECT PIPELINE")
    print("=" * 60)
    print(f"\nTarget: {segment_name}")
    print(f"Product: {product}")
    print(f"Goal: {goal}\n")

    # Step 1: Research Persona
    print("--- STEP 1: Research Persona ---")
    persona_agent = PersonaResearcherAgent()
    persona = persona_agent.run(segment_name, product, goal, extra_context)
    print(f"\n[Pipeline] Persona created:")
    print(f"  - Segment: {persona.segment_name}")
    print(f"  - Age: {persona.age_range}")
    print(f"  - Job: {persona.job_title}")
    print(f"  - Awareness: {persona.awareness_level}")
    print(f"  - Top Pain: {persona.pain_points[0][:40]}...")

    # Step 2: Design Sequence
    print("\n--- STEP 2: Design Sequence ---")
    architect_agent = SequenceArchitectAgent()
    briefs = architect_agent.run(persona, product, goal, cta_url)
    print(f"[Pipeline] Created {len(briefs)} email briefs")

    # Step 3: Write Emails
    print("\n--- STEP 3: Write Emails ---")
    writer_agent = EmailWriterAgent()
    emails = writer_agent.write_sequence(briefs, persona)
    print("\n[Pipeline] Email word counts:")
    for email in emails:
        print(f"  - Email {email.email_number}: {email.word_count} words")

    # Step 4: Score Emails
    print("\n--- STEP 4: Score Emails ---")
    scorer_agent = EmailScorerAgent()
    scores = scorer_agent.score_sequence(emails, briefs, persona)

    # Step 5: Rewrite Loop
    print("\n--- STEP 5: Quality Gate (Rewrite if needed) ---")
    rewrite_loops = 0

    while rewrite_loops < MAX_REWRITE_LOOPS:
        failed_emails = [
            (i, score) for i, score in enumerate(scores)
            if not score.passed
        ]

        if not failed_emails:
            print(f"[Pipeline] All emails passed! ({rewrite_loops} rewrite loops)")
            break

        print(f"\n[Pipeline] Rewrite loop {rewrite_loops + 1}: "
              f"{len(failed_emails)} emails need improvement")

        for idx, score in failed_emails:
            email_num = emails[idx].email_number
            print(f"[Pipeline] Email {email_num} failed with score "
                  f"{score.total_score} — rewriting...")

            # Rewrite the email with feedback
            new_email = writer_agent.rewrite_email(
                emails[idx],
                briefs[idx],
                persona,
                score.feedback
            )
            emails[idx] = new_email

            # Re-score
            new_score = scorer_agent.score_email(
                new_email,
                briefs[idx],
                persona
            )
            scores[idx] = new_score

            print(f"[Pipeline] Email {email_num} new score: "
                  f"{new_score.total_score} "
                  f"({'PASS' if new_score.passed else 'FAIL'})")

        rewrite_loops += 1

    if rewrite_loops >= MAX_REWRITE_LOOPS:
        print(f"[Pipeline] Max rewrite loops ({MAX_REWRITE_LOOPS}) reached")

    # Check final status
    all_passed = all(score.passed for score in scores)

    # Step 6: CRM Enrollment
    print("\n--- STEP 6: CRM Enrollment ---")
    crm = CRMMock()
    enrolled_count = crm.enroll_segment(segment_name, product)
    print(f"[Pipeline] Enrolled {enrolled_count} contacts")

    # Step 7: Save Sequence
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    filename = f"output/sequence_{segment_name.replace(' ', '_').lower()}_{timestamp}.json"

    sequence = NurtureSequence(
        segment_name=segment_name,
        product=product,
        goal=goal,
        persona=persona,
        briefs=briefs,
        emails=emails,
        scores=scores,
        all_passed=all_passed,
        total_rewrite_loops=rewrite_loops
    )

    with open(filename, "w", encoding="utf-8") as f:
        json.dump(json.loads(sequence.json()), f, indent=2)

    print(f"[Pipeline] Sequence saved to: {filename}")

    # Step 8: Final Summary
    print("\n" + "=" * 60)
    print("=== SEQUENCE COMPLETE ===")
    print("=" * 60)

    for email, score in zip(emails, scores):
        status = "✓ PASS" if score.passed else "✗ FAIL"
        print(f"Email {email.email_number}: {email.subject[:40]}... | "
              f"Score: {score.total_score}/100 | "
              f"Open Rate: {score.predicted_open_rate} | "
              f"{status}")

    print(f"\nRewrite loops: {rewrite_loops}")
    print(f"All passed: {'Yes' if all_passed else 'No'}")
    print(f"Enrolled: {enrolled_count} contacts")
    print("=" * 60 + "\n")

    return sequence


if __name__ == "__main__":
    run_pipeline(
        segment_name="Young Professionals",
        product="AI Insurance Dashboard — Know Your Coverage",
        goal="Drive free dashboard signups",
        cta_url="https://yourdashboard.co.za/free",
        extra_context="""
        South African adults aged 25-35 starting their careers.
        They have basic insurance but don't understand their policies.
        Key fear: discovering a coverage gap too late when they need to claim.
        Differentiator: plain-language breakdown of any policy in minutes.
        """
    )
