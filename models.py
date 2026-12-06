from datetime import date
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field


# ==========================================
# PARTICIPANT
# ==========================================

class Participant(BaseModel):

    model_config = ConfigDict(extra="forbid")

    name: str
    role: str | None


# ==========================================
# ACTION ITEM
# ==========================================

class ActionItem(BaseModel):

    model_config = ConfigDict(extra="forbid")

    task: str
    owner: str | None
    deadline: date | None


# ==========================================
# MEETING ANALYSIS
# ==========================================

class MeetingAnalysis(BaseModel):

    model_config = ConfigDict(extra="forbid")

    participants: list[Participant]

    executive_summary: str

    discussion_points: list[str]

    decisions: list[str]

    action_items: list[ActionItem]

    unresolved_issues: list[str]

    risks: list[str]

    next_meeting: date | None


# ==========================================
# API METADATA
# ==========================================

class AnalysisMetadata(BaseModel):

    model: str

    response_id: str

    input_tokens: int | None = None

    output_tokens: int | None = None

    total_tokens: int | None = None

    latency: float

    estimated_cost: float | None = None

    actual_cost_estimate: float | None = None

    effective_tps: float | None = None

    finish_reason: str

    validation: str = "passed"


# ==========================================
# SAVED MEETING RECORD
# ==========================================

class MeetingRecord(BaseModel):

    meeting_id: str = Field(
        default_factory=lambda: str(uuid4())
    )

    title: str

    meeting_date: date | None = None

    audience: str

    summary_length: str

    analysis: MeetingAnalysis

    metadata: AnalysisMetadata
