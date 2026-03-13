"""
Chat engine: guided question flow with predefined options.
Builds a user profile from answers.
"""

import uuid
from dataclasses import dataclass, field, asdict


QUESTIONS = [
    {
        "id": "work_type",
        "question": "What type of work interests you most?",
        "options": [
            {"label": "Helping customers", "value": "customer_service"},
            {"label": "Organising and operations", "value": "operations"},
            {"label": "Working with data or technology", "value": "analytical"},
            {"label": "Leading and managing people", "value": "leadership"},
            {"label": "Food and hospitality", "value": "food"},
            {"label": "Not sure yet", "value": "unsure"},
        ],
    },
    {
        "id": "experience",
        "question": "What best describes your recent experience?",
        "options": [
            {"label": "Retail or customer service", "value": "retail"},
            {"label": "Admin or office support", "value": "admin"},
            {"label": "Operations or logistics", "value": "logistics"},
            {"label": "Food service or hospitality", "value": "food"},
            {"label": "Technology or data", "value": "tech"},
            {"label": "Team leadership or management", "value": "management"},
            {"label": "Something else entirely", "value": "other"},
        ],
    },
    {
        "id": "goal",
        "question": "What are you looking for right now?",
        "options": [
            {"label": "Best fit for my current skills", "value": "similar"},
            {"label": "A small step into a new area", "value": "adjacent"},
            {"label": "A bigger career change", "value": "stretch"},
            {"label": "I'm exploring — show me everything", "value": "explore"},
        ],
    },
    {
        "id": "priority",
        "question": "Which matters most to you right now?",
        "options": [
            {"label": "Stability and security", "value": "stability"},
            {"label": "Career progression", "value": "progression"},
            {"label": "Flexibility and work-life balance", "value": "flexibility"},
            {"label": "Learning new skills", "value": "learning"},
            {"label": "Finding a better fit", "value": "better_fit"},
        ],
    },
    {
        "id": "people_pref",
        "question": "How much do you enjoy working with people?",
        "options": [
            {"label": "Love it — the more interaction the better", "value": "high"},
            {"label": "Happy with some, but not all day", "value": "medium"},
            {"label": "Prefer working independently", "value": "low"},
        ],
    },
    {
        "id": "seniority_pref",
        "question": "What level of role are you looking for?",
        "options": [
            {"label": "Entry level — getting started", "value": "entry"},
            {"label": "Experienced — building on what I know", "value": "mid"},
            {"label": "Senior or specialist", "value": "senior"},
            {"label": "Leadership or management", "value": "manager"},
            {"label": "Open to any level", "value": "any"},
        ],
    },
]


@dataclass
class UserProfile:
    session_id: str = ""
    work_type_pref: str = ""
    experience_area: str = ""
    goal: str = ""
    priority: str = ""
    people_facing_pref: float = 0.5
    operational_pref: float = 0.5
    analytical_pref: float = 0.5
    leadership_pref: float = 0.5
    change_appetite: str = "similar"
    seniority_pref: str = "any"
    inferred_strengths: list = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


# Map answer values to dimension adjustments
DIMENSION_MAP = {
    "work_type": {
        "customer_service": {"people_facing_pref": 0.9, "operational_pref": 0.4},
        "operations": {"operational_pref": 0.9, "people_facing_pref": 0.4},
        "analytical": {"analytical_pref": 0.9, "operational_pref": 0.2},
        "leadership": {"leadership_pref": 0.9, "people_facing_pref": 0.6},
        "food": {"people_facing_pref": 0.7, "operational_pref": 0.7},
        "unsure": {},  # Keep defaults
    },
    "experience": {
        "retail": {"people_facing_pref": 0.8},
        "admin": {"analytical_pref": 0.5, "operational_pref": 0.5},
        "logistics": {"operational_pref": 0.8},
        "food": {"people_facing_pref": 0.6, "operational_pref": 0.6},
        "tech": {"analytical_pref": 0.9},
        "management": {"leadership_pref": 0.8},
        "other": {},
    },
    "goal": {
        "similar": {"change_appetite": "similar"},
        "adjacent": {"change_appetite": "adjacent"},
        "stretch": {"change_appetite": "stretch"},
        "explore": {"change_appetite": "stretch"},
    },
    "priority": {
        "stability": {},
        "progression": {"leadership_pref": 0.6},
        "flexibility": {},
        "learning": {"analytical_pref": 0.6},
        "better_fit": {},
    },
    "people_pref": {
        "high": {"people_facing_pref": 0.9},
        "medium": {"people_facing_pref": 0.5},
        "low": {"people_facing_pref": 0.2},
    },
    "seniority_pref": {
        "entry": {"seniority_pref": "entry"},
        "mid": {"seniority_pref": "mid"},
        "senior": {"seniority_pref": "senior"},
        "manager": {"seniority_pref": "manager", "leadership_pref": 0.8},
        "any": {"seniority_pref": "any"},
    },
}

# Infer strengths from answers
STRENGTH_MAP = {
    "work_type": {
        "customer_service": ["Customer Service", "Communication"],
        "operations": ["Organisation", "Problem Solving"],
        "analytical": ["Data Analysis", "Problem Solving"],
        "leadership": ["Leadership", "Communication"],
        "food": ["Food Preparation", "Team Work"],
    },
    "experience": {
        "retail": ["Customer Service", "Sales"],
        "admin": ["Organisation", "IT Systems"],
        "logistics": ["Stock Management", "Organisation"],
        "food": ["Food Preparation", "Health & Safety"],
        "tech": ["Technical Skills", "Problem Solving"],
        "management": ["Leadership", "Team Work"],
    },
}


class ChatSession:
    def __init__(self):
        self.session_id = str(uuid.uuid4())
        self.profile = UserProfile(session_id=self.session_id)
        self.current_step = 0
        self.answers = {}

    def get_current_question(self) -> dict | None:
        if self.current_step >= len(QUESTIONS):
            return None
        q = QUESTIONS[self.current_step].copy()
        q["step"] = self.current_step
        q["total_steps"] = len(QUESTIONS)
        return q

    def answer(self, question_id: str, value: str) -> dict | None:
        """Process an answer and return the next question (or None if done)."""
        self.answers[question_id] = value

        # Apply dimension adjustments
        dim_map = DIMENSION_MAP.get(question_id, {})
        adjustments = dim_map.get(value, {})
        for key, val in adjustments.items():
            if isinstance(val, (int, float)):
                setattr(self.profile, key, val)
            else:
                setattr(self.profile, key, val)

        # Store raw answer
        if question_id == "work_type":
            self.profile.work_type_pref = value
        elif question_id == "experience":
            self.profile.experience_area = value
        elif question_id == "goal":
            pass  # Handled by dimension map
        elif question_id == "priority":
            self.profile.priority = value
            self.profile.goal = value

        # Infer strengths
        strength_map = STRENGTH_MAP.get(question_id, {})
        new_strengths = strength_map.get(value, [])
        for s in new_strengths:
            if s not in self.profile.inferred_strengths:
                self.profile.inferred_strengths.append(s)

        self.current_step += 1
        return self.get_current_question()

    def is_complete(self) -> bool:
        return self.current_step >= len(QUESTIONS)

    def get_profile(self) -> UserProfile:
        return self.profile
