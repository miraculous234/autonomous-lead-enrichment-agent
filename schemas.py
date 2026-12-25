
from typing import List, Optional
from pydantic import BaseModel, Field


class ContactPoint(BaseModel):
    email: str = ""


class TeamMember(BaseModel):
    name: str
    role: Optional[str] = None
    linkedin_url: Optional[str] = None


class CompanyIntelligence(BaseModel):
    domain: str

    company_overview: str = Field(
        default="",
        description="Exactly two concise sentences about the company"
    )

    target_audience: str = ""

    contact_points: List[ContactPoint] = Field(
        default_factory=list
    )

    leadership_team: List[TeamMember] = Field(
        default_factory=list
    )

    data_confidence_score: float = Field(
        default=0.0,
        ge=0.0,
        le=1.0
    )

    missing_information: List[str] = Field(
        default_factory=list
    )

    sources: List[str] = Field(
        default_factory=list
    )
