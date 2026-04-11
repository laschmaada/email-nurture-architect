"""Email Writer Agent - generates nurture emails using Gemini."""
import google.genai as genai
from config import GEMINI_API_KEY, GEMINI_MODEL_PRO
from schemas.models import EmailBrief, LeadPersona, Email


class EmailWriterAgent:
    """Agent that writes personalized nurture emails."""

    def __init__(self):
        """Initialize the Gemini client."""
        self.client = genai.Client(api_key=GEMINI_API_KEY)
        print("[Writer] Ready")

    def write_email(self, brief: EmailBrief, persona: LeadPersona,
                    previous_emails: list[Email] = None,
                    feedback: str = None) -> Email:
        """Write a single email based on the brief and persona.

        Args:
            brief: The EmailBrief specification
            persona: The target LeadPersona
            previous_emails: Previous emails in sequence for continuity
            feedback: Specific rewrite instructions

        Returns:
            Email: The generated email
        """
        system_context = self._build_system_context(persona, previous_emails, feedback)
        user_prompt = self._build_user_prompt(brief)

        prompt = f"{system_context}\n\n{user_prompt}"
        response = self.client.models.generate_content(
            model=GEMINI_MODEL_PRO,
            contents=prompt
        )

        email = self._parse_response(response.text, brief)
        return email

    def write_sequence(self, briefs: list[EmailBrief],
                       persona: LeadPersona) -> list[Email]:
        """Write all 5 emails in the sequence.

        Args:
            briefs: List of 5 EmailBrief objects
            persona: The target LeadPersona

        Returns:
            list[Email]: 5 generated emails
        """
        emails = []
        for i, brief in enumerate(briefs, 1):
            print(f"[Writer] Writing email {i} of 5...")
            email = self.write_email(brief, persona, emails)
            emails.append(email)
        return emails

    def rewrite_email(self, email: Email, brief: EmailBrief,
                      persona: LeadPersona, feedback: str) -> Email:
        """Rewrite an email based on feedback.

        Args:
            email: The email to rewrite
            brief: The original EmailBrief
            persona: The target LeadPersona
            feedback: Specific rewrite instructions

        Returns:
            Email: The rewritten email
        """
        print(f"[Writer] Rewriting email {brief.email_number} based on feedback...")
        return self.write_email(brief, persona, None, feedback)

    def _build_system_context(self, persona: LeadPersona,
                              previous_emails: list[Email] = None,
                              feedback: str = None) -> str:
        """Build the system context with writing rules and persona."""
        context = f"""You are an expert email copywriter specializing in South African insurance marketing.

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

WRITING RULES:
1. Open with a one-sentence hook that speaks directly to a pain point
2. Short paragraphs — maximum 3 sentences each
3. Never use insurance jargon without explaining it
4. Use "you" and "your family" throughout (not "we" or "our customers")
5. Reference Rand values where relevant (e.g., "under R500/month")
6. Every email ends with ONE clear CTA — never multiple CTAs
7. Emails should be 150-250 words (concise, respects inbox)
8. Match the tone specified in the brief exactly
9. Write for South African context — local references where appropriate
"""

        if previous_emails:
            context += "\nPREVIOUS EMAILS IN SEQUENCE:\n"
            for prev in previous_emails[-2:]:  # Last 2 for context
                context += f"\nEmail {prev.email_number}: {prev.subject}\n"
                context += f"Key message: {prev.body[:200]}...\n"
            context += "\nMaintain continuity with previous emails. Don't repeat points already made.\n"

        if feedback:
            context += f"\nREWRITE INSTRUCTIONS:\n{feedback}\n"

        return context

    def _build_user_prompt(self, brief: EmailBrief) -> str:
        """Build the user prompt with brief details."""
        return f"""Write the following email:

EMAIL SPECIFICATION:
- Email Number: {brief.email_number}
- Subject Line: {brief.subject}
- Alternative Subject: {brief.subject_alt}
- Goal: {brief.goal}
- Key Message: {brief.key_message}
- Send Day: {brief.send_day}
- Tone: {brief.tone}
- CTA Text: {brief.cta_text}
- CTA URL: {brief.cta_url}

INSTRUCTIONS:
1. Use the subject line exactly as specified
2. Write the full email body in markdown format
3. Include preview text (the snippet shown in inbox)
4. Keep the tone matching the brief exactly
5. Word count: 150-250 words

RETURN FORMAT:
Subject: {brief.subject}
Preview Text: [preview text for inbox]
Body:
[full email body in markdown]
"""

    def _parse_response(self, text: str, brief: EmailBrief) -> Email:
        """Parse Gemini response into Email object."""
        lines = text.strip().split('\n')

        subject = brief.subject
        preview_text = ""
        body_lines = []
        in_body = False

        for line in lines:
            line = line.strip()
            if not line:
                continue

            if line.lower().startswith('subject:'):
                subject = line.split(':', 1)[1].strip()
            elif line.lower().startswith('preview text:'):
                preview_text = line.split(':', 1)[1].strip()
            elif line.lower().startswith('body:'):
                in_body = True
            elif in_body:
                body_lines.append(line)

        body = '\n'.join(body_lines).strip()

        # If no explicit body section, use everything after preview text
        if not body:
            # Find where body might start
            for i, line in enumerate(lines):
                if line.strip().lower().startswith('body:'):
                    body = '\n'.join(lines[i+1:]).strip()
                    break

        # Fallback: if still no body, assume everything after subject/preview is body
        if not body:
            start_idx = 0
            for i, line in enumerate(lines):
                if line.strip().lower().startswith('preview text:'):
                    start_idx = i + 1
            body = '\n'.join(lines[start_idx:]).strip()
            # Remove "Body:" if present
            if body.lower().startswith('body:'):
                body = body[5:].strip()

        return Email(
            email_number=brief.email_number,
            subject=brief.subject,
            subject_alt=brief.subject_alt,
            preview_text=preview_text,
            body=body,
            cta_text=brief.cta_text,
            cta_url=brief.cta_url,
            send_day=brief.send_day
        )
