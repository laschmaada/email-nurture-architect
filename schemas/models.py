"""Pydantic models for the Email Nurture Architect system."""
from datetime import datetime
from typing import List
from pydantic import BaseModel, validator, Field


class LeadPersona(BaseModel):
    """Defines a target persona for email nurturing."""
    segment_name: str = Field(..., description="e.g. 'Young Professionals'")
    age_range: str
    job_title: str
    pain_points: List[str]
    goals: List[str]
    objections: List[str] = Field(
        ...,
        description="Reasons they might not convert"
    )
    preferred_tone: str
    trigger_event: str = Field(
        ...,
        description="What made them enter this funnel"
    )
    awareness_level: str = Field(
        ...,
        description="unaware / problem-aware / solution-aware / ready-to-buy"
    )

    @validator('awareness_level')
    def awareness_level_must_be_valid(cls, v):
        allowed = {'unaware', 'problem-aware', 'solution-aware', 'ready-to-buy'}
        if v not in allowed:
            raise ValueError(f'awareness_level must be one of {allowed}')
        return v


class EmailBrief(BaseModel):
    """Brief/specification for a single nurture email."""
    email_number: int = Field(..., ge=1, le=5, description="Email position 1-5")
    subject: str
    subject_alt: str = Field(..., description="A/B test alternative subject line")
    goal: str = Field(..., description="What this email should achieve")
    key_message: str
    send_day: int = Field(..., ge=0, description="Day in sequence to send")
    tone: str
    cta_text: str
    cta_url: str = ""


class Email(BaseModel):
    """A fully generated nurture email."""
    email_number: int
    subject: str
    subject_alt: str
    preview_text: str = Field(
        ...,
        description="The snippet shown in inbox before opening"
    )
    body: str = Field(..., description="Full email body in markdown")
    cta_text: str
    cta_url: str = ""
    send_day: int
    word_count: int = 0

    @validator('word_count', always=True)
    def compute_word_count(cls, v, values):
        """Compute word count from body text."""
        body = values.get('body', '')
        return len(body.split()) if body else 0


class EmailScore(BaseModel):
    """Quality score for a generated email."""
    email_number: int
    subject_score: int = Field(..., ge=0, le=25, description="Subject line quality")
    personalization_score: int = Field(
        ...,
        ge=0,
        le=25,
        description="How well it speaks to persona"
    )
    value_score: int = Field(
        ...,
        ge=0,
        le=25,
        description="Clarity of value offered"
    )
    cta_score: int = Field(..., ge=0, le=25, description="CTA strength")
    total_score: int = 0
    passed: bool = False
    predicted_open_rate: str = Field(
        ...,
        description="low / medium / high"
    )
    feedback: str
    priority_fixes: List[str]

    @validator('total_score', always=True)
    def compute_total_score(cls, v, values):
        """Sum of all four component scores."""
        scores = [
            values.get('subject_score', 0) or 0,
            values.get('personalization_score', 0) or 0,
            values.get('value_score', 0) or 0,
            values.get('cta_score', 0) or 0
        ]
        return sum(scores)

    @validator('passed', always=True)
    def compute_passed(cls, v, values):
        """Pass if total score >= 75."""
        total = values.get('total_score', 0) or 0
        return total >= 75

    @validator('predicted_open_rate')
    def open_rate_must_be_valid(cls, v):
        allowed = {'low', 'medium', 'high'}
        if v not in allowed:
            raise ValueError(f'predicted_open_rate must be one of {allowed}')
        return v


class NurtureSequence(BaseModel):
    """Complete nurture sequence for a persona."""
    segment_name: str
    product: str
    goal: str
    persona: LeadPersona
    briefs: List[EmailBrief]
    emails: List[Email]
    scores: List[EmailScore]
    all_passed: bool = False
    total_rewrite_loops: int = 0
    created_at: str = ""

    @validator('created_at', always=True)
    def set_created_at(cls, v):
        """Set creation timestamp if not provided."""
        if not v:
            return datetime.utcnow().isoformat()
        return v


class CRMContact(BaseModel):
    """Contact record from CRM integration."""
    id: str
    name: str
    email: str
    segment: str
    enrolled_in_sequence: bool = False
    enrolled_at: str = ""
