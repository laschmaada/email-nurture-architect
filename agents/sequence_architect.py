"""Sequence Architect Agent - designs 5-email nurture sequences using Gemini."""
import json
import google.genai as genai
from config import GEMINI_API_KEY, GEMINI_MODEL_PRO
from schemas.models import LeadPersona, EmailBrief


class SequenceArchitectAgent:
    """Agent that designs strategic 5-email nurture sequences."""

    def __init__(self):
        """Initialize the Gemini client."""
        self.client = genai.Client(api_key=GEMINI_API_KEY)
        print("[Architect] Ready")

    def run(self, persona: LeadPersona, product: str, goal: str,
            cta_url: str = "#") -> list[EmailBrief]:
        """Design a 5-email sequence for the given persona.

        Args:
            persona: The target LeadPersona
            product: The product being marketed
            goal: The campaign goal
            cta_url: The call-to-action URL

        Returns:
            list[EmailBrief]: 5 email briefs for the sequence
        """
        prompt = self._build_prompt(persona, product, goal, cta_url)
        response = self.client.models.generate_content(
            model=GEMINI_MODEL_PRO,
            contents=prompt
        )
        json_str = self._strip_markdown_fences(response.text)
        data = json.loads(json_str)
        briefs = [EmailBrief(**brief_data) for brief_data in data]
        self._print_overview(briefs)
        return briefs

    def _build_prompt(self, persona: LeadPersona, product: str,
                      goal: str, cta_url: str) -> str:
        """Build the sequence design prompt for Gemini."""
        return f"""Design a strategic 5-email nurture sequence for this persona:

PERSONA PROFILE:
- Segment: {persona.segment_name}
- Age Range: {persona.age_range}
- Job Title: {persona.job_title}
- Awareness Level: {persona.awareness_level}
- Preferred Tone: {persona.preferred_tone}
- Pain Points: {', '.join(persona.pain_points)}
- Goals: {', '.join(persona.goals)}
- Objections: {', '.join(persona.objections)}
- Trigger Event: {persona.trigger_event}

PRODUCT: {product}
CAMPAIGN GOAL: {goal}
CTA URL: {cta_url}

DESIGN A 5-EMAIL DRIP SEQUENCE:

Email 1 (Day 0): AWARENESS
- Purpose: Address the pain point, educate, no hard sell
- Goal: Build awareness and establish trust

Email 2 (Day 2): EDUCATION
- Purpose: Teach something valuable related to their pain
- Goal: Position as helpful expert

Email 3 (Day 4): SOCIAL PROOF
- Purpose: Share a story, testimonial, or evidence
- Goal: Build credibility and trust

Email 4 (Day 7): OBJECTION HANDLING
- Purpose: Tackle the top objection directly
- Goal: Remove barriers to conversion

Email 5 (Day 10): CONVERSION
- Purpose: Clear offer with strong CTA
- Goal: Drive the desired action

RETURN ONLY A VALID JSON ARRAY of 5 EmailBrief objects:
[
  {{
    "email_number": 1,
    "subject": "...",
    "subject_alt": "...(A/B variant)...",
    "goal": "...",
    "key_message": "...",
    "send_day": 0,
    "tone": "...",
    "cta_text": "...",
    "cta_url": "{cta_url}"
  }},
  {{
    "email_number": 2,
    "subject": "...",
    "subject_alt": "...",
    "goal": "...",
    "key_message": "...",
    "send_day": 2,
    "tone": "...",
    "cta_text": "...",
    "cta_url": "{cta_url}"
  }},
  ... (3 more emails following the pattern)
]

REQUIREMENTS:
- Use send_day values: 0, 2, 4, 7, 10
- Each email must have a different tone that evolves with the sequence stage
- Subject lines must be UNDER 50 CHARACTERS (count carefully)
- Subject alternatives should be meaningfully different for A/B testing
- Tone should start softer in early emails and become more direct/conversion-focused
- CTA text should evolve from soft (e.g., "Learn More") to strong (e.g., "Get Started")
- Match content to persona's pain points and objections
- NO markdown fences, raw JSON array only
"""

    def _strip_markdown_fences(self, text: str) -> str:
        """Remove markdown code fences from response."""
        text = text.strip()
        if text.startswith("```json"):
            text = text[7:]
        elif text.startswith("```"):
            text = text[3:]
        if text.endswith("```"):
            text = text[:-3]
        return text.strip()

    def _print_overview(self, briefs: list[EmailBrief]) -> None:
        """Print sequence overview."""
        print("\n" + "=" * 60)
        print("SEQUENCE ARCHITECTURE")
        print("=" * 60)
        for brief in briefs:
            print(f"Email {brief.email_number} (Day {brief.send_day}): {brief.goal}")
        print("=" * 60)


if __name__ == "__main__":
    # Create mock LeadPersona for testing
    mock_persona = LeadPersona(
        segment_name="Young Professionals",
        age_range="25-34",
        job_title="Junior Software Developer",
        pain_points=[
            "Unsure if current insurance covers enough",
            "Too busy to research insurance options",
            "Worried about premiums eating into savings"
        ],
        goals=[
            "Get affordable insurance that actually covers what I need",
            "Save time on insurance admin",
            "Feel financially secure"
        ],
        objections=[
            "Insurance seems complicated",
            "Don't trust insurance companies",
            "Think I'm too young to worry about this"
        ],
        preferred_tone="Professional but casual, tech-savvy",
        trigger_event="Received first salary increase, considering insurance",
        awareness_level="problem-aware"
    )

    agent = SequenceArchitectAgent()
    briefs = agent.run(
        persona=mock_persona,
        product="AI Insurance Dashboard",
        goal="Drive free dashboard signups",
        cta_url="https://dashboard.insurance-app.co.za/signup"
    )

    print("\nFull Sequence Briefs:")
    for brief in briefs:
        print(f"\n--- Email {brief.email_number} ---")
        print(f"Subject: {brief.subject}")
        print(f"Alt Subject: {brief.subject_alt}")
        print(f"Goal: {brief.goal}")
        print(f"Key Message: {brief.key_message}")
        print(f"Send Day: {brief.send_day}")
        print(f"Tone: {brief.tone}")
        print(f"CTA: {brief.cta_text}")
