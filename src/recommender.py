"""
Recommendation engine: match user profile to enriched roles.
Transparent, explainable scoring.
"""

import math
from src.chat_engine import UserProfile
from src.role_store import RoleStore
from src.enricher import CAREER_LADDERS


SENIORITY_MAP = {
    "entry": ["Entry"],
    "mid": ["Mid", "Entry"],
    "senior": ["Senior", "Mid"],
    "manager": ["Manager", "Lead", "Senior"],
    "any": ["Entry", "Mid", "Senior", "Lead", "Manager"],
}

# Map experience to preferred role families
EXPERIENCE_TO_FAMILIES = {
    "retail": ["Retail"],
    "admin": ["Corporate", "Finance", "HR"],
    "logistics": ["Logistics", "Operations"],
    "food": ["Cafe"],
    "tech": ["Tech", "Data & Digital"],
    "management": [],  # Any family
    "other": [],
}


def compute_dimension_score(profile: UserProfile, role: dict) -> float:
    """Cosine-like similarity between user preferences and role dimensions."""
    user_vec = [
        profile.people_facing_pref,
        profile.operational_pref,
        profile.analytical_pref,
        profile.leadership_pref,
    ]
    role_vec = [
        role["people_facing"],
        role["operational"],
        role["analytical"],
        role["leadership"],
    ]

    dot = sum(u * r for u, r in zip(user_vec, role_vec))
    mag_u = math.sqrt(sum(u * u for u in user_vec)) or 1
    mag_r = math.sqrt(sum(r * r for r in role_vec)) or 1

    return dot / (mag_u * mag_r)


def compute_skill_overlap(profile: UserProfile, role: dict) -> tuple[float, list[str]]:
    """Compute skill overlap between user strengths and role skills."""
    user_skills = set(profile.inferred_strengths)
    role_skills = set(role["skills"])

    if not user_skills or not role_skills:
        return 0.0, []

    overlap = user_skills & role_skills
    score = len(overlap) / max(len(user_skills), 1)
    return score, sorted(overlap)


def matches_seniority(profile: UserProfile, role: dict) -> bool:
    """Check if role seniority matches user preference."""
    allowed = SENIORITY_MAP.get(profile.seniority_pref, SENIORITY_MAP["any"])
    return role["seniority"] in allowed


def matches_family(profile: UserProfile, role: dict) -> bool:
    """Check if role family matches user experience/preference."""
    preferred = EXPERIENCE_TO_FAMILIES.get(profile.experience_area, [])
    if not preferred:
        return True  # No preference = matches all
    return role["role_family"] in preferred


def categorize(dim_score: float, skill_score: float, family_match: bool,
               seniority_match: bool, change_appetite: str) -> str:
    """Categorize a recommendation as best_fit, adjacent, or future_path."""
    total = dim_score * 0.6 + skill_score * 0.4

    if family_match and seniority_match and total > 0.4:
        return "best_fit"
    elif family_match or (seniority_match and total > 0.3):
        return "adjacent"
    else:
        return "future_path"


def confidence_label(score: float) -> str:
    if score > 0.7:
        return "high"
    elif score > 0.4:
        return "medium"
    return "low"


def generate_rationale(role: dict, matched_skills: list[str], category: str,
                       profile: UserProfile) -> tuple[str, str]:
    """Generate human-readable rationale and 'why it fits' explanation."""
    title = role["normalized_title"]
    family = role["role_family"]

    # Rationale
    parts = []
    if matched_skills:
        parts.append(f"Your strengths in {', '.join(matched_skills[:3])} align well with this role")
    if role["career_change_friendly"] and profile.change_appetite in ("adjacent", "stretch"):
        parts.append("This role is accessible for career changers")
    if not parts:
        parts.append(f"This {family.lower()} role matches your preferred work style")
    rationale = ". ".join(parts) + "."

    # Why it fits
    if category == "best_fit":
        why = f"{title} is a strong match because it closely aligns with your experience and preferences."
    elif category == "adjacent":
        why = f"{title} is a step into {family.lower()} that builds on your transferable skills."
    else:
        why = f"{title} could be a future goal — it would develop your {family.lower()} expertise."

    return rationale, why


def recommend(profile: UserProfile, store: RoleStore,
              max_results: int = 15) -> list[dict]:
    """Generate ranked recommendations for a user profile."""
    scored = []

    for role in store.roles:
        # Skip roles with no useful content
        if not role["skills"]:
            continue

        seniority_match = matches_seniority(profile, role)
        family_match = matches_family(profile, role)
        dim_score = compute_dimension_score(profile, role)
        skill_score, matched_skills = compute_skill_overlap(profile, role)

        # Combined score
        total_score = dim_score * 0.6 + skill_score * 0.4

        # Boost for family match
        if family_match:
            total_score *= 1.2

        # Boost for seniority match
        if seniority_match:
            total_score *= 1.1

        # Slight boost for popular roles (more postings = more openings)
        if role["source_count"] > 10:
            total_score *= 1.05

        category = categorize(dim_score, skill_score, family_match,
                              seniority_match, profile.change_appetite)

        rationale, why = generate_rationale(role, matched_skills, category, profile)

        scored.append({
            "role_id": role["role_id"],
            "normalized_title": role["normalized_title"],
            "role_family": role["role_family"],
            "seniority": role["seniority"],
            "category": category,
            "confidence": confidence_label(total_score),
            "score": round(total_score, 3),
            "rationale": rationale,
            "matched_strengths": matched_skills,
            "why_it_fits": why,
            "source_count": role["source_count"],
        })

    # Sort by score descending
    scored.sort(key=lambda x: x["score"], reverse=True)

    # Pick top results ensuring category diversity
    best_fit = [r for r in scored if r["category"] == "best_fit"][:5]
    adjacent = [r for r in scored if r["category"] == "adjacent"][:5]
    future = [r for r in scored if r["category"] == "future_path"][:5]

    results = best_fit + adjacent + future
    return results[:max_results]


def get_career_paths(role_family: str) -> dict | None:
    """Get career ladder for a role family."""
    return CAREER_LADDERS.get(role_family)
