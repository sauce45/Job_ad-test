"""
Role enrichment: extract skills, classify families, compute work-style dimensions.

Uses deterministic keyword-based extraction for the MVP.
Can be extended with Claude API for higher-quality enrichment.
"""

import json
import re
from pathlib import Path

INPUT_PATH = Path(__file__).parent.parent / "data" / "processed" / "role_archetypes.json"
OUTPUT_PATH = Path(__file__).parent.parent / "data" / "processed" / "roles_enriched.json"

# --- Role Family Classification ---

FAMILY_KEYWORDS = {
    "Retail": ["store", "customer service", "checkout", "shop", "retail", "one stop", "branch", "merchandis", "replenishment", "shelf", "till"],
    "Cafe": ["cafe", "coffee", "barista", "chef", "kitchen", "bakery", "food", "catering", "front of house", "back of house"],
    "Logistics": ["delivery", "driver", "warehouse", "distribution", "supply chain", "transport", "logistics", "picker", "stock", "forklift", "hgv", "lgv", "18t", "dispatch"],
    "Tech": ["software", "engineer", "developer", "devops", "cloud", "data engineer", "machine learning", "cyber", "security", "platform", "infrastructure", "sre", "qa engineer", "automation", "full stack", "frontend", "backend", "ios", "android"],
    "Data & Digital": ["data analyst", "data scientist", "bi ", "business intelligence", "analytics", "digital", "product manager", "product owner", "ux", "ui ", "design"],
    "Finance": ["finance", "accountant", "accounting", "treasury", "audit", "tax", "payroll", "commercial analyst", "financial"],
    "HR": ["hr ", "human resource", "people partner", "talent", "recruitment", "recruiter", "learning", "training", "l&d"],
    "Marketing": ["marketing", "brand", "campaign", "communications", "media", "creative", "content"],
    "Operations": ["operations", "process", "continuous improvement", "lean", "shift manager", "shift leader", "maintenance", "technician", "engineer", "facilities", "property"],
    "Pharmacy": ["pharmacy", "pharmacist", "dispens"],
    "Corporate": ["legal", "compliance", "governance", "risk", "strategy", "planning", "director", "head of", "vp ", "chief"],
}

# --- Seniority Classification ---

SENIORITY_PATTERNS = {
    "Manager": [r"\bmanager\b", r"\bhead of\b", r"\bdirector\b", r"\bvp\b", r"\bchief\b", r"\bgm\b"],
    "Lead": [r"\blead\b", r"\bleader\b", r"\bsenior manager\b", r"\bprincipal\b", r"\bteam leader\b", r"\bshift leader\b"],
    "Senior": [r"\bsenior\b", r"\bsr\b", r"\biii\b", r"\bstaff\b"],
    "Mid": [r"\bii\b", r"\bspecialist\b", r"\banalyst\b", r"\bcoordinator\b", r"\badvisor\b"],
    "Entry": [r"\bassistant\b", r"\bapprentice\b", r"\bintern\b", r"\bjunior\b", r"\btrainee\b", r"\bteam member\b", r"\bgraduate\b"],
}

# --- Skill Extraction Keywords ---

SKILL_KEYWORDS = {
    "Customer Service": ["customer", "service", "client", "guest", "hospitality"],
    "Communication": ["communication", "communicate", "interpersonal", "stakeholder"],
    "Team Work": ["team", "collaborate", "collaboration", "teamwork", "together"],
    "Leadership": ["lead", "leader", "leadership", "manage", "motivate", "mentor", "coach"],
    "Problem Solving": ["problem solving", "troubleshoot", "resolve", "solution", "analytical"],
    "Organisation": ["organis", "organiz", "planning", "prioriti", "time management"],
    "Data Analysis": ["data", "analysis", "analytics", "reporting", "insight", "sql", "excel", "python", "tableau", "power bi"],
    "Technical Skills": ["technical", "technology", "software", "coding", "programming", "engineering"],
    "Project Management": ["project management", "agile", "scrum", "delivery", "programme"],
    "Financial Acumen": ["financial", "budget", "cost", "revenue", "p&l", "profit"],
    "Health & Safety": ["health and safety", "h&s", "food safety", "hygiene", "compliance"],
    "Driving": ["driving", "driver", "licence", "license", "cpc", "hgv", "lgv"],
    "Food Preparation": ["food preparation", "cooking", "recipe", "menu", "kitchen"],
    "Sales": ["sales", "selling", "upsell", "target", "conversion"],
    "Stock Management": ["stock", "inventory", "replenishment", "availability"],
    "IT Systems": ["it system", "sap", "microsoft", "office 365", "crm", "erp"],
    "Negotiation": ["negotiation", "negotiate", "contract", "supplier"],
    "Continuous Improvement": ["continuous improvement", "lean", "six sigma", "kaizen", "process improvement"],
}

# Skills that transfer well between roles
TRANSFERABLE_SKILL_SET = {
    "Customer Service", "Communication", "Team Work", "Leadership",
    "Problem Solving", "Organisation", "Project Management", "Sales",
    "Financial Acumen", "Continuous Improvement",
}


def classify_family(title: str, about: str) -> str:
    """Classify a role into a family based on title and description."""
    combined = (title + " " + about).lower()
    scores = {}
    for family, keywords in FAMILY_KEYWORDS.items():
        score = sum(1 for kw in keywords if kw in combined)
        if score > 0:
            scores[family] = score

    if not scores:
        return "Other"
    return max(scores, key=scores.get)


def classify_seniority(title: str) -> str:
    """Classify seniority from title."""
    title_lower = title.lower()
    for level, patterns in SENIORITY_PATTERNS.items():
        for pat in patterns:
            if re.search(pat, title_lower):
                return level
    return "Entry"


def extract_skills(about: str, responsibilities: str, requirements: str) -> tuple[list[str], list[str]]:
    """Extract skills and transferable skills from text."""
    combined = (about + " " + responsibilities + " " + requirements).lower()
    found_skills = []
    transferable = []

    for skill_name, keywords in SKILL_KEYWORDS.items():
        if any(kw in combined for kw in keywords):
            found_skills.append(skill_name)
            if skill_name in TRANSFERABLE_SKILL_SET:
                transferable.append(skill_name)

    return found_skills, transferable


def extract_list_items(text: str) -> list[str]:
    """Extract bullet-point or numbered list items from text."""
    if not text:
        return []
    # Split on common bullet patterns
    items = re.split(r"\n\s*[-•*]\s*|\n\s*\d+[.)]\s*", text)
    # Clean and filter
    result = []
    for item in items:
        item = item.strip()
        if len(item) > 10 and len(item) < 300:
            result.append(item)
    return result[:10]  # Cap at 10


def compute_dimensions(title: str, about: str, responsibilities: str, requirements: str) -> dict:
    """Compute work-style dimension scores (0-1) from text."""
    combined = (title + " " + about + " " + responsibilities + " " + requirements).lower()

    def score(keywords: list[str], max_hits: int = 5) -> float:
        hits = sum(1 for kw in keywords if kw in combined)
        return min(hits / max_hits, 1.0)

    return {
        "people_facing": score([
            "customer", "client", "service", "front of house", "hospitality",
            "people", "team member", "face to face", "helping", "support",
            "greeting", "selling", "advise", "assist",
        ]),
        "operational": score([
            "operational", "logistics", "warehouse", "delivery", "stock",
            "process", "shift", "equipment", "manual", "physical",
            "maintenance", "transport", "dispatch", "forklift", "picking",
        ]),
        "analytical": score([
            "data", "analysis", "analytics", "report", "insight",
            "digital", "technology", "software", "system", "sql",
            "python", "excel", "model", "algorithm", "research",
        ]),
        "leadership": score([
            "lead", "leader", "manage", "manager", "director",
            "supervise", "mentor", "coach", "head of", "team leader",
            "strategic", "vision", "governance", "senior",
        ]),
    }


def is_career_change_friendly(seniority: str, skills: list[str]) -> bool:
    """Heuristic: entry-level roles with transferable skills are career-change friendly."""
    if seniority in ("Entry", "Mid"):
        transferable_count = sum(1 for s in skills if s in TRANSFERABLE_SKILL_SET)
        return transferable_count >= 2
    return False


def find_adjacent_roles(enriched: list[dict], min_shared_skills: int = 3) -> None:
    """Pre-compute adjacent roles based on shared skills and family."""
    for role in enriched:
        role_skills = set(role["skills"])
        adjacents = []
        for other in enriched:
            if other["role_id"] == role["role_id"]:
                continue
            shared = role_skills & set(other["skills"])
            if len(shared) >= min_shared_skills:
                adjacents.append((other["role_id"], len(shared)))

        # Keep top 5 by shared skill count
        adjacents.sort(key=lambda x: x[1], reverse=True)
        role["adjacent_role_ids"] = [a[0] for a in adjacents[:5]]


# --- Career Ladders ---

CAREER_LADDERS = {
    "Retail": {
        "path_name": "Retail Career Path",
        "steps": ["Customer Service Assistant", "Team Leader", "Shift Leader", "Shift Manager", "Store Manager"],
        "description": "Progress from customer-facing roles into store leadership",
    },
    "Cafe": {
        "path_name": "Cafe Career Path",
        "steps": ["Cafe Team Member", "Cafe Chef", "Cafe Team Leader", "Cafe Manager"],
        "description": "Grow from team member into cafe management",
    },
    "Logistics": {
        "path_name": "Logistics Career Path",
        "steps": ["Picker", "Delivery Driver", "Warehouse Team Leader", "Distribution Manager", "Logistics Manager"],
        "description": "Move from operations into logistics leadership",
    },
    "Tech": {
        "path_name": "Technology Career Path",
        "steps": ["Junior Developer", "Software Engineer", "Senior Engineer", "Staff Engineer", "Engineering Manager"],
        "description": "Technical growth from junior to senior engineering",
    },
    "Data & Digital": {
        "path_name": "Data & Digital Career Path",
        "steps": ["Data Analyst", "Senior Analyst", "Data Scientist", "Analytics Manager"],
        "description": "Grow analytical capabilities into leadership",
    },
    "Operations": {
        "path_name": "Operations Career Path",
        "steps": ["Operations Assistant", "Operations Coordinator", "Operations Manager", "Head of Operations"],
        "description": "Move from operational support into management",
    },
    "Finance": {
        "path_name": "Finance Career Path",
        "steps": ["Finance Assistant", "Accountant", "Finance Manager", "Finance Director"],
        "description": "Build financial expertise into leadership",
    },
    "HR": {
        "path_name": "HR Career Path",
        "steps": ["HR Assistant", "HR Advisor", "HR Business Partner", "Head of HR"],
        "description": "Develop people management expertise",
    },
    "Pharmacy": {
        "path_name": "Pharmacy Career Path",
        "steps": ["Pharmacy Assistant", "Dispenser", "Pharmacist", "Pharmacy Manager"],
        "description": "Grow within pharmacy from support to leadership",
    },
}


def enrich_all(archetypes: list[dict]) -> list[dict]:
    """Enrich all role archetypes."""
    enriched = []

    for arch in archetypes:
        title = arch["normalized_title"]
        about = arch["about_role"]
        resp = arch["responsibilities"]
        reqs = arch["requirements"]

        family = classify_family(title, about)
        seniority = classify_seniority(title)
        skills, transferable = extract_skills(about, resp, reqs)
        dims = compute_dimensions(title, about, resp, reqs)
        responsibilities = extract_list_items(resp)
        requirements = extract_list_items(reqs)

        role = {
            "role_id": arch["role_id"],
            "raw_titles": arch["raw_titles"],
            "normalized_title": title,
            "role_family": family,
            "seniority": seniority,
            "description": about[:500] if about else "",
            "responsibilities": responsibilities,
            "requirements": requirements,
            "skills": skills,
            "transferable_skills": transferable,
            "people_facing": dims["people_facing"],
            "operational": dims["operational"],
            "analytical": dims["analytical"],
            "leadership": dims["leadership"],
            "career_change_friendly": is_career_change_friendly(seniority, skills),
            "adjacent_role_ids": [],
            "career_ladder": CAREER_LADDERS.get(family, {}).get("path_name", ""),
            "source_job_ids": arch["source_job_ids"],
            "source_count": arch["source_count"],
        }
        enriched.append(role)

    # Pre-compute adjacency
    print("Computing adjacent roles...")
    find_adjacent_roles(enriched, min_shared_skills=3)

    return enriched


def run():
    """Run enrichment on pipeline output."""
    print("=== Role Enrichment ===")

    with open(INPUT_PATH) as f:
        archetypes = json.load(f)
    print(f"Loaded {len(archetypes)} archetypes")

    enriched = enrich_all(archetypes)

    # Save
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_PATH, "w") as f:
        json.dump(enriched, f, indent=2, default=str)
    print(f"Saved {len(enriched)} enriched roles to {OUTPUT_PATH}")

    # Stats
    families = {}
    for r in enriched:
        families[r["role_family"]] = families.get(r["role_family"], 0) + 1
    print("\nRole families:")
    for fam, count in sorted(families.items(), key=lambda x: -x[1]):
        print(f"  {fam}: {count}")

    seniorities = {}
    for r in enriched:
        seniorities[r["seniority"]] = seniorities.get(r["seniority"], 0) + 1
    print("\nSeniority distribution:")
    for sen, count in sorted(seniorities.items(), key=lambda x: -x[1]):
        print(f"  {sen}: {count}")

    career_friendly = sum(1 for r in enriched if r["career_change_friendly"])
    print(f"\nCareer-change friendly roles: {career_friendly}")

    with_adjacents = sum(1 for r in enriched if r["adjacent_role_ids"])
    print(f"Roles with adjacent suggestions: {with_adjacents}")


if __name__ == "__main__":
    run()
