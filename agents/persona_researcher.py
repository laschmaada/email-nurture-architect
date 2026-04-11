"""Persona Researcher Agent - uses Gemini to research and create lead personas."""
import json
import google.genai as genai
from config import GEMINI_API_KEY, GEMINI_MODEL_PRO
from schemas.models import LeadPersona


class PersonaResearcherAgent:
    """Agent that researches and creates detailed LeadPersona profiles."""

    def __init__(self):
        """Initialize the Gemini client."""
        self.client = genai.Client(api_key=GEMINI_API_KEY)
        print("[Persona] Ready")

    def run(self, segment_name: str, product: str, goal: str,
            extra_context: str = "") -> LeadPersona:
        """Research and create a persona for the given segment.

        Args:
            segment_name: The target segment (e.g., "Young Professionals")
            product: The product being marketed
            goal: The campaign goal
            extra_context: Additional context about the segment

        Returns:
            LeadPersona: Validated persona object
        """
        prompt = self._build_prompt(segment_name, product, goal, extra_context)
        response = self.client.models.generate_content(
            model=GEMINI_MODEL_PRO,
            contents=prompt
        )
        json_str = self._strip_markdown_fences(response.text)
        data = json.loads(json_str)
        persona = LeadPersona(**data)
        top_pain = persona.pain_points[0] if persona.pain_points else "N/A"
        print(f"[Persona] {persona.segment_name} | "
              f"{persona.awareness_level} | Top pain: {top_pain[:30]}...")
        return persona

    def _build_prompt(self, segment_name: str, product: str,
                      goal: str, extra_context: str) -> str:
        """Build the research prompt for Gemini."""
        context_block = f"""
Additional Context:
{extra_context}
""" if extra_context else ""

        return f"""Research and create a detailed LeadPersona for an email nurture campaign.

INPUT:
- Segment: {segment_name}
- Product: {product}
- Campaign Goal: {goal}
{context_block}

TASK:
Create a realistic, research-based persona for this South African market segment. Consider:
- Local economic conditions and concerns
- Insurance industry context in South Africa
- Cultural and lifestyle factors relevant to the segment
- Common pain points for this demographic in the local market

RETURN ONLY VALID JSON matching this exact schema:
{{
  "segment_name": "...",
  "age_range": "...",
  "job_title": "...",
  "pain_points": ["...", "...", "..."],
  "goals": ["...", "...", "..."],
  "objections": ["...", "...", "..."],
  "preferred_tone": "...",
  "trigger_event": "...",
  "awareness_level": "..."
}}

REQUIREMENTS:
- segment_name: Use the input segment name exactly
- age_range: e.g., "25-34", "35-50", "50-65", "65+"
- job_title: Realistic job for South African market
- pain_points: 3-5 specific pain points relevant to insurance/financial planning
- goals: 3-5 goals they want to achieve
- objections: 3-5 reasons they might not convert
- preferred_tone: e.g., "professional but friendly", "urgent and direct", "warm and empathetic"
- trigger_event: What happened that made them consider this product
- awareness_level: One of: "unaware", "problem-aware", "solution-aware", "ready-to-buy"
- Use South African context throughout — reference local concerns where relevant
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


if __name__ == "__main__":
    agent = PersonaResearcherAgent()
    persona = agent.run(
        segment_name="Young Professionals",
        product="AI Insurance Dashboard",
        goal="Drive free dashboard signups"
    )
    print("\n" + "=" * 50)
    print("FULL PERSONA:")
    print("=" * 50)
    print(persona.json(indent=2))
