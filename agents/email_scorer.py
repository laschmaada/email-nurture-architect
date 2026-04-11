"""Email Scorer Agent - evaluates emails against quality rubric using Gemini."""
import json
import google.genai as genai
from config import GEMINI_API_KEY, GEMINI_MODEL_PRO
from schemas.models import Email, EmailBrief, LeadPersona, EmailScore


class EmailScorerAgent:
    """Agent that scores nurture emails against quality rubric."""

    def __init__(self):
        """Initialize the Gemini client."""
        self.client = genai.Client(api_key=GEMINI_API_KEY)
        print("[Scorer] Ready")

    def score_email(self, email: Email, brief: EmailBrief,
                    persona: LeadPersona) -> EmailScore:
        """Score a single email against the quality rubric.

        Args:
            email: The Email to score
            brief: The EmailBrief specification
            persona: The target LeadPersona

        Returns:
            EmailScore: Scoring results
        """
        prompt = self._build_prompt(email, brief, persona)
        response = self.client.models.generate_content(
            model=GEMINI_MODEL_PRO,
            contents=prompt
        )
        data = json.loads(self._strip_markdown_fences(response.text))
        return EmailScore(**data)

    def score_sequence(self, emails: list[Email], briefs: list[EmailBrief],
                       persona: LeadPersona) -> list[EmailScore]:
        """Score all emails in the sequence.

        Args:
            emails: List of 5 Email objects
            briefs: List of 5 EmailBrief objects
            persona: The target LeadPersona

        Returns:
            list[EmailScore]: 5 scoring results
        """
        scores = []
        for i, (email, brief) in enumerate(zip(emails, briefs), 1):
            print(f"[Scorer] Scoring email {i} of 5...")
            score = self.score_email(email, brief, persona)
            scores.append(score)
        return scores

    def _build_prompt(self, email: Email, brief: EmailBrief,
                      persona: LeadPersona) -> str:
        """Build the scoring prompt for Gemini."""
        return f"""Score this email against the quality rubric.

PERSONA PROFILE:
- Segment: {persona.segment_name}
- Age Range: {persona.age_range}
- Job Title: {persona.job_title}
- Awareness Level: {persona.awareness_level}
- Preferred Tone: {persona.preferred_tone}
- Pain Points: {', '.join(persona.pain_points)}
- Goals: {', '.join(persona.goals)}

EMAIL TO SCORE:
- Subject: {email.subject}
- Alternative Subject: {email.subject_alt}
- Preview Text: {email.preview_text}
- Body: {email.body}
- CTA Text: {email.cta_text}

EMAIL BRIEF (what this email was supposed to achieve):
- Goal: {brief.goal}
- Key Message: {brief.key_message}
- Tone: {brief.tone}

SCORING RUBRIC (100 points total):

1. SUBJECT LINE (0-25):
   25: Compelling, curiosity-driven, under 50 chars,
       personalised to persona pain point
   15: Clear but generic, does not stand out in inbox
   5:  Vague, too long, or sounds like spam

2. PERSONALIZATION (0-25):
   25: Reader feels this was written specifically for them,
       references their specific situation and pain points
   15: Some personalization but feels like a template
   5:  Generic, could be sent to anyone

3. VALUE CLARITY (0-25):
   25: Instantly clear what value the reader gets,
       specific and tangible benefit stated
   15: Value is implied but not clearly stated
   5:  Confusing, no clear benefit to reader

4. CTA STRENGTH (0-25):
   25: Single clear action, low friction, specific about
       what happens next, creates curiosity
   15: CTA present but generic (e.g. Click here, Learn more)
   5:  Missing, multiple CTAs, or confusing

PREDICTED OPEN RATE:
- "high" if subject_score >= 20
- "medium" if subject_score >= 12
- "low" if subject_score < 12

RETURN ONLY VALID JSON matching this exact schema:
{{
  "email_number": {email.email_number},
  "subject_score": [0-25],
  "personalization_score": [0-25],
  "value_score": [0-25],
  "cta_score": [0-25],
  "total_score": 0,
  "passed": false,
  "predicted_open_rate": "low|medium|high",
  "feedback": "Detailed feedback on strengths and weaknesses",
  "priority_fixes": ["List of specific changes needed", "..."]
}}

SCORING NOTES:
- Be honest and critical — this email needs to score 75+ to pass
- priority_fixes should be actionable specific improvements
- feedback should explain WHY each score was given
- NO markdown fences, raw JSON only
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
