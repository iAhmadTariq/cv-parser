from pydantic import BaseModel, Field, field_validator, EmailStr
from typing import List, Optional
from datetime import date

# ============================================================================
# CONTACT INFORMATION
# ============================================================================
class ContactInfo(BaseModel):
    """Personal contact details"""
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    linkedin: Optional[str] = None
    github: Optional[str] = None
    website: Optional[str] = None
    location: Optional[str] = None  # City, Country

    @field_validator('phone')
    @classmethod
    def clean_phone(cls, v):
        """Remove spaces and dashes from phone"""
        if v:
            return v.replace(' ', '').replace('-', '')
        return v


# ============================================================================
# EDUCATION
# ============================================================================
class Education(BaseModel):
    """Educational background"""
    degree: Optional[str] = Field(None, description="Degree type: BS, MS, PhD, FSc, etc.")
    field: Optional[str] = Field(None, description="Major/specialization: Computer Science, Engineering, etc.")
    university: Optional[str] = Field(None, description="Full institution name")
    country: Optional[str] = Field(None, description="Country code or name")
    location: Optional[str] = Field(None, description="City, Country")
    start: Optional[str] = Field(None, description="Start year YYYY")
    end: Optional[str] = Field(None, description="End year YYYY or 'Present'")
    gpa: Optional[float] = Field(None, ge=0, le=4.0, description="Grade point average")
    scale: Optional[float] = Field(4.0, description="GPA scale (usually 4.0)")
    honors: Optional[str] = Field(None, description="Dean's list, cum laude, etc.")

    @field_validator('degree')
    @classmethod
    def normalize_degree(cls, v):
        """Standardize degree names"""
        if not v:
            return v
        degree_map = {
            "bachelor's": "Bachelor",
            "bs": "Bachelor of Science",
            "ba": "Bachelor of Arts",
            "fsc": "FSc",
            "master's": "Master",
            "ms": "Master of Science",
            "phd": "PhD",
        }
        v_lower = v.lower().strip()
        for key, standard in degree_map.items():
            if key in v_lower:
                return standard
        return v


# ============================================================================
# EXPERIENCE
# ============================================================================
class Experience(BaseModel):
    """Work experience and internships"""
    title: Optional[str] = Field(None, description="Job title/role")
    org: Optional[str] = Field(None, description="Company/organization name")
    location: Optional[str] = Field(None, description="City, Country")
    start: Optional[str] = Field(None, description="Start date YYYY-MM")
    end: Optional[str] = Field(None, description="End date YYYY-MM or 'Present'")
    duration_months: Optional[int] = Field(None, ge=0, description="Total months worked")
    domain: Optional[str] = Field(None, description="Industry/domain: AI/ML, Web Dev, etc.")
    responsibilities: Optional[List[str]] = Field(default_factory=list, description="Bullet points of work done")
    achievements: Optional[List[str]] = Field(default_factory=list, description="Key accomplishments")
    
    @field_validator('duration_months')
    @classmethod
    def calculate_duration(cls, v, info):
        """Auto-calculate duration if not provided"""
        if v is not None:
            return v
        # Try to calculate from start/end dates
        # (Implementation depends on date parsing logic)
        return v


# ============================================================================
# PROJECTS
# ============================================================================
class Project(BaseModel):
    """Academic, personal, or professional projects"""
    title: Optional[str] = Field(None, description="Project name")
    description: Optional[str] = Field(None, description="Brief summary of project")
    role: Optional[str] = Field(None, description="Your role: Lead, Team Member, etc.")
    technologies: Optional[List[str]] = Field(default_factory=list, description="Tech stack used")
    start: Optional[str] = Field(None, description="Start date YYYY-MM")
    end: Optional[str] = Field(None, description="End date YYYY-MM or 'Present'")
    year: Optional[int] = Field(None, ge=1990, le=2030, description="Year completed (if single year)")
    domain: Optional[str] = Field(None, description="Domain: ML, Web, Robotics, etc.")
    github: Optional[str] = Field(None, description="GitHub repo link")
    demo: Optional[str] = Field(None, description="Live demo link")
    achievements: Optional[List[str]] = Field(default_factory=list, description="Key results/metrics")


# ============================================================================
# PUBLICATIONS
# ============================================================================
class Publication(BaseModel):
    """Research publications and papers"""
    title: Optional[str] = Field(None, description="Paper title")
    venue: Optional[str] = Field(None, description="Conference/Journal name")
    year: Optional[int] = Field(None, ge=1990, le=2030)
    type: Optional[str] = Field(None, description="conference, journal, preprint, workshop")
    authors: Optional[List[str]] = Field(default_factory=list, description="List of authors")
    author_position: Optional[str] = Field(None, description="first, second, last, middle")
    doi: Optional[str] = Field(None, description="DOI link")
    citations: Optional[int] = Field(None, ge=0, description="Citation count")
    
    @field_validator('type')
    @classmethod
    def normalize_type(cls, v):
        """Standardize publication types"""
        if not v:
            return v
        type_map = {
            "conf": "conference",
            "journal": "journal",
            "workshop": "workshop",
            "arxiv": "preprint"
        }
        v_lower = v.lower()
        return type_map.get(v_lower, v)


# ============================================================================
# AWARDS & CERTIFICATIONS
# ============================================================================
class Award(BaseModel):
    """Awards, honors, and certifications"""
    title: Optional[str] = Field(None, description="Award/certification name")
    issuer: Optional[str] = Field(None, description="Awarding organization")
    year: Optional[int] = Field(None, ge=1990, le=2030, description="Year received")
    date: Optional[str] = Field(None, description="Exact date if available")
    type: Optional[str] = Field(None, description="fellowship, certification, best_paper, honor, scholarship")
    credential_id: Optional[str] = Field(None, description="Certificate ID")
    credential_url: Optional[str] = Field(None, description="Verification link")
    expiry: Optional[str] = Field(None, description="Expiration date if applicable")
    
    @field_validator('type')
    @classmethod
    def normalize_award_type(cls, v):
        """Standardize award types"""
        if not v:
            return "honor"  # Default
        type_map = {
            "cert": "certification",
            "certificate": "certification",
            "fellowship": "fellowship",
            "scholarship": "scholarship",
            "competition": "honor",
            "best paper": "best_paper"
        }
        v_lower = v.lower()
        for key, standard in type_map.items():
            if key in v_lower:
                return standard
        return v


# ============================================================================
# SKILLS
# ============================================================================
class SkillCategory(BaseModel):
    """Categorized skills for better organization"""
    category: str = Field(..., description="Category: Programming, ML/AI, Tools, Soft Skills, etc.")
    skills: List[str] = Field(default_factory=list, description="List of skills in this category")


# ============================================================================
# EXTRACURRICULAR ACTIVITIES
# ============================================================================
class Extracurricular(BaseModel):
    """Volunteer work, clubs, events"""
    title: Optional[str] = Field(None, description="Activity name")
    organization: Optional[str] = Field(None, description="Organization name")
    role: Optional[str] = Field(None, description="Your role/position")
    start: Optional[str] = Field(None, description="Start date")
    end: Optional[str] = Field(None, description="End date")
    description: Optional[List[str]] = Field(default_factory=list, description="Responsibilities/achievements")
    location: Optional[str] = Field(None, description="City, Country")


# ============================================================================
# MAIN CV SCHEMA
# ============================================================================
class CVData(BaseModel):
    """
    Complete CV/Resume data structure.
    Matches HR Assistant scoring requirements while being flexible.
    """
    # Personal Information
    name: Optional[str] = Field(None, description="Full name")
    title: Optional[str] = Field(None, description="Professional title/headline")
    summary: Optional[str] = Field(None, description="Professional summary/bio")
    contact_info: Optional[ContactInfo] = Field(None, description="Contact details")
    
    # Core Sections (REQUIRED for scoring)
    Skills: List[str] = Field(default_factory=list, description="All skills (flattened list)")
    education: List[Education] = Field(default_factory=list, description="Educational background")
    experience: List[Experience] = Field(default_factory=list, description="Work experience")
    publications: List[Publication] = Field(default_factory=list, description="Research publications")
    awards: List[Award] = Field(default_factory=list, description="Awards and certifications")
    projects: List[Project] = Field(default_factory=list, description="Notable projects")
    
    # Additional Sections
    skill_categories: Optional[List[SkillCategory]] = Field(None, description="Skills organized by category")
    extracurricular: Optional[List[Extracurricular]] = Field(None, description="Volunteer work, clubs")
    interests: Optional[List[str]] = Field(default_factory=list, description="Personal interests")
    languages: Optional[List[str]] = Field(default_factory=list, description="Spoken languages")
    
    # Metadata
    last_updated: Optional[str] = Field(None, description="Last update date")
    
    class Config:
        json_schema_extra = {
            "example": {
                "name": "Mansoor Abid",
                "title": "Machine Learning Engineer",
                "Skills": ["Python", "TensorFlow", "PyTorch"],
                "education": [{
                    "degree": "Bachelor of Science",
                    "field": "Computer Science",
                    "university": "NUST",
                    "start": "2022",
                    "end": "2026",
                    "gpa": 3.8,
                    "scale": 4.0
                }],
                "experience": [{
                    "title": "Career-Prep Fellow",
                    "org": "AMAL Academy",
                    "start": "2025-05",
                    "end": "Present",
                    "duration_months": 3,
                    "domain": "Education"
                }]
            }
        }