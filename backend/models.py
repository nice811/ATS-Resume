from dataclasses import dataclass, field
from typing import List, Optional
from datetime import datetime


@dataclass
class Contact:
    email: str = ""
    phone: str = ""
    linkedin: str = ""
    github: str = ""
    website: str = ""
    address: str = ""


@dataclass
class Education:
    id: str = ""
    school: str = ""
    major: str = ""
    degree: str = ""
    start_date: str = ""
    end_date: str = ""
    description: str = ""
    gpa: str = ""


@dataclass
class WorkExperience:
    id: str = ""
    company: str = ""
    position: str = ""
    start_date: str = ""
    end_date: str = ""
    current: bool = False
    description: str = ""
    achievements: List[str] = field(default_factory=list)


@dataclass
class Project:
    id: str = ""
    name: str = ""
    role: str = ""
    start_date: str = ""
    end_date: str = ""
    description: str = ""
    achievements: List[str] = field(default_factory=list)
    technologies: List[str] = field(default_factory=list)
    link: str = ""


@dataclass
class Skill:
    category: str = ""
    items: List[str] = field(default_factory=list)


@dataclass
class Award:
    id: str = ""
    name: str = ""
    issuer: str = ""
    date: str = ""
    description: str = ""


@dataclass
class Language:
    name: str = ""
    level: str = ""


@dataclass
class ResumeData:
    user_id: str = ""
    name: str = ""
    title: str = ""
    summary: str = ""
    contact: Contact = field(default_factory=Contact)
    education: List[Education] = field(default_factory=list)
    work_experience: List[WorkExperience] = field(default_factory=list)
    projects: List[Project] = field(default_factory=list)
    skills: List[Skill] = field(default_factory=list)
    awards: List[Award] = field(default_factory=list)
    languages: List[Language] = field(default_factory=list)
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self) -> dict:
        return {
            "user_id": self.user_id,
            "name": self.name,
            "title": self.title,
            "summary": self.summary,
            "contact": {
                "email": self.contact.email,
                "phone": self.contact.phone,
                "linkedin": self.contact.linkedin,
                "github": self.contact.github,
                "website": self.contact.website,
                "address": self.contact.address,
            },
            "education": [
                {
                    "id": e.id,
                    "school": e.school,
                    "major": e.major,
                    "degree": e.degree,
                    "start_date": e.start_date,
                    "end_date": e.end_date,
                    "description": e.description,
                    "gpa": e.gpa,
                }
                for e in self.education
            ],
            "work_experience": [
                {
                    "id": w.id,
                    "company": w.company,
                    "position": w.position,
                    "start_date": w.start_date,
                    "end_date": w.end_date,
                    "current": w.current,
                    "description": w.description,
                    "achievements": w.achievements,
                }
                for w in self.work_experience
            ],
            "projects": [
                {
                    "id": p.id,
                    "name": p.name,
                    "role": p.role,
                    "start_date": p.start_date,
                    "end_date": p.end_date,
                    "description": p.description,
                    "achievements": p.achievements,
                    "technologies": p.technologies,
                    "link": p.link,
                }
                for p in self.projects
            ],
            "skills": [
                {
                    "category": s.category,
                    "items": s.items,
                }
                for s in self.skills
            ],
            "awards": [
                {
                    "id": a.id,
                    "name": a.name,
                    "issuer": a.issuer,
                    "date": a.date,
                    "description": a.description,
                }
                for a in self.awards
            ],
            "languages": [
                {
                    "name": l.name,
                    "level": l.level,
                }
                for l in self.languages
            ],
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "ResumeData":
        contact_data = data.get("contact", {})
        return cls(
            user_id=data.get("user_id", ""),
            name=data.get("name", ""),
            title=data.get("title", ""),
            summary=data.get("summary", ""),
            contact=Contact(
                email=contact_data.get("email", ""),
                phone=contact_data.get("phone", ""),
                linkedin=contact_data.get("linkedin", ""),
                github=contact_data.get("github", ""),
                website=contact_data.get("website", ""),
                address=contact_data.get("address", ""),
            ),
            education=[
                Education(**e) for e in data.get("education", [])
            ],
            work_experience=[
                WorkExperience(**w) for w in data.get("work_experience", [])
            ],
            projects=[
                Project(**p) for p in data.get("projects", [])
            ],
            skills=[
                Skill(**s) for s in data.get("skills", [])
            ],
            awards=[
                Award(**a) for a in data.get("awards", [])
            ],
            languages=[
                Language(**l) for l in data.get("languages", [])
            ],
            created_at=data.get("created_at", datetime.now().isoformat()),
            updated_at=data.get("updated_at", datetime.now().isoformat()),
        )


RESUME_JSON_SCHEMA = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "type": "object",
    "properties": {
        "user_id": {"type": "string"},
        "name": {"type": "string"},
        "title": {"type": "string"},
        "summary": {"type": "string"},
        "contact": {
            "type": "object",
            "properties": {
                "email": {"type": "string"},
                "phone": {"type": "string"},
                "linkedin": {"type": "string"},
                "github": {"type": "string"},
                "website": {"type": "string"},
                "address": {"type": "string"},
            },
        },
        "education": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "id": {"type": "string"},
                    "school": {"type": "string"},
                    "major": {"type": "string"},
                    "degree": {"type": "string"},
                    "start_date": {"type": "string"},
                    "end_date": {"type": "string"},
                    "description": {"type": "string"},
                    "gpa": {"type": "string"},
                },
            },
        },
        "work_experience": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "id": {"type": "string"},
                    "company": {"type": "string"},
                    "position": {"type": "string"},
                    "start_date": {"type": "string"},
                    "end_date": {"type": "string"},
                    "current": {"type": "boolean"},
                    "description": {"type": "string"},
                    "achievements": {"type": "array", "items": {"type": "string"}},
                },
            },
        },
        "projects": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "id": {"type": "string"},
                    "name": {"type": "string"},
                    "role": {"type": "string"},
                    "start_date": {"type": "string"},
                    "end_date": {"type": "string"},
                    "description": {"type": "string"},
                    "achievements": {"type": "array", "items": {"type": "string"}},
                    "technologies": {"type": "array", "items": {"type": "string"}},
                    "link": {"type": "string"},
                },
            },
        },
        "skills": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "category": {"type": "string"},
                    "items": {"type": "array", "items": {"type": "string"}},
                },
            },
        },
        "awards": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "id": {"type": "string"},
                    "name": {"type": "string"},
                    "issuer": {"type": "string"},
                    "date": {"type": "string"},
                    "description": {"type": "string"},
                },
            },
        },
        "languages": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "level": {"type": "string"},
                },
            },
        },
    },
}
