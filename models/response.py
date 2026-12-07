from pydantic import BaseModel


class Internship(BaseModel):
    id: str
    title: str
    company: str
    location: str
    date_posted: str
    url: str
    source: str
    description: str
    salary: str | None = None
    duration: str | None = None
    remote: bool = False
    match_score: int | None = None
    matching_skills: list[str] | None = None
    missing_skills: list[str] | None = None


class SearchResponse(BaseModel):
    results: list[Internship]
    total: int
    query: str
    duration_ms: float


class SuggestionResponse(BaseModel):
    suggestions: list[str]


class MatchSkillsRequest(BaseModel):
    technical_skills: list[str]
    work_skills: list[str]
    resume_skills: list[str]
    title: str
    description: str


class CategoryBreakdown(BaseModel):
    technical: int
    work: int
    resume: int


class MatchSkillsResponse(BaseModel):
    overall_match_percentage: int
    category_breakdown: CategoryBreakdown
    missing_critical_skills: list[str]


class ContactInfo(BaseModel):
    name: str | None = None
    email: str | None = None
    phone: str | None = None
    linkedin: str | None = None
    github: str | None = None
    website: str | None = None


class SectionChecklist(BaseModel):
    education: bool
    experience: bool
    projects: bool
    skills: bool
    summary: bool
    contact_info: bool


class ImprovementTip(BaseModel):
    priority: str  # High, Medium, Low
    category: str  # Formatting, Content, Skills, Metrics
    message: str


class SkillsCategorized(BaseModel):
    technical_skills: list[str] = []
    work_skills: list[str] = []
    resume_skills: list[str] = []


class ResumeAnalysisResponse(BaseModel):
    ats_score: int
    contact_info: ContactInfo
    summary: str | None = None
    skills_categorized: SkillsCategorized
    section_checklist: SectionChecklist
    improvements: list[ImprovementTip]
    recommended_roles: list[str]
    skills_gap: list[str]


