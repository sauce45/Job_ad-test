"""
Test personas: verify the recommendation engine produces sensible results.
"""

import json
import sys
sys.path.insert(0, ".")

from src.chat_engine import ChatSession
from src.role_store import get_store
from src.recommender import recommend

PERSONAS = [
    {
        "name": "Retail Customer Service Veteran",
        "answers": [
            ("work_type", "customer_service"),
            ("experience", "retail"),
            ("goal", "similar"),
            ("priority", "stability"),
            ("people_pref", "high"),
            ("seniority_pref", "entry"),
        ],
        "expect_families": ["Retail"],
        "expect_strengths": ["Customer Service", "Communication", "Sales"],
    },
    {
        "name": "Tech Career Changer",
        "answers": [
            ("work_type", "analytical"),
            ("experience", "other"),
            ("goal", "stretch"),
            ("priority", "learning"),
            ("people_pref", "low"),
            ("seniority_pref", "entry"),
        ],
        "expect_families": ["Tech", "Data & Digital"],
        "expect_strengths": ["Data Analysis", "Problem Solving"],
    },
    {
        "name": "Aspiring Manager from Logistics",
        "answers": [
            ("work_type", "leadership"),
            ("experience", "logistics"),
            ("goal", "adjacent"),
            ("priority", "progression"),
            ("people_pref", "medium"),
            ("seniority_pref", "manager"),
        ],
        "expect_families": ["Logistics", "Operations"],
        "expect_strengths": ["Leadership", "Communication", "Stock Management", "Organisation"],
    },
    {
        "name": "Cafe Team Member Looking for Best Fit",
        "answers": [
            ("work_type", "food"),
            ("experience", "food"),
            ("goal", "similar"),
            ("priority", "better_fit"),
            ("people_pref", "high"),
            ("seniority_pref", "entry"),
        ],
        "expect_families": ["Cafe", "Retail"],
        "expect_strengths": ["Food Preparation", "Health & Safety"],
    },
    {
        "name": "Open Explorer — Not Sure",
        "answers": [
            ("work_type", "unsure"),
            ("experience", "other"),
            ("goal", "explore"),
            ("priority", "flexibility"),
            ("people_pref", "medium"),
            ("seniority_pref", "any"),
        ],
        "expect_families": [],  # Could be anything
        "expect_strengths": [],
    },
]


def run_persona(persona: dict) -> dict:
    """Run a persona through the chat and return results."""
    session = ChatSession()
    for qid, val in persona["answers"]:
        session.answer(qid, val)

    profile = session.get_profile()
    store = get_store()
    recs = recommend(profile, store)

    return {
        "profile": profile.to_dict(),
        "recommendations": recs,
    }


def test_all():
    """Run all test personas and print results."""
    all_pass = True

    for persona in PERSONAS:
        print(f"\n{'='*60}")
        print(f"Persona: {persona['name']}")
        print(f"{'='*60}")

        result = run_persona(persona)
        profile = result["profile"]
        recs = result["recommendations"]

        print(f"Profile: people={profile['people_facing_pref']:.1f} "
              f"ops={profile['operational_pref']:.1f} "
              f"analytical={profile['analytical_pref']:.1f} "
              f"leadership={profile['leadership_pref']:.1f}")
        print(f"Change appetite: {profile['change_appetite']}")
        print(f"Strengths: {profile['inferred_strengths']}")
        print(f"Recommendations ({len(recs)}):")

        best_fit = [r for r in recs if r["category"] == "best_fit"]
        adjacent = [r for r in recs if r["category"] == "adjacent"]
        future = [r for r in recs if r["category"] == "future_path"]

        for cat, items in [("Best fit", best_fit), ("Adjacent", adjacent), ("Future", future)]:
            if items:
                print(f"  {cat}:")
                for r in items[:3]:
                    print(f"    - {r['normalized_title']} ({r['role_family']}, {r['confidence']})")

        # Validate expectations
        if persona["expect_families"]:
            best_families = set(r["role_family"] for r in best_fit)
            expected = set(persona["expect_families"])
            if not best_families & expected:
                print(f"  WARNING: Expected families {expected} in best-fit but got {best_families}")
                all_pass = False
            else:
                print(f"  PASS: Found expected families in best-fit")

        if persona["expect_strengths"]:
            actual_strengths = set(profile["inferred_strengths"])
            expected_strengths = set(persona["expect_strengths"])
            missing = expected_strengths - actual_strengths
            if missing:
                print(f"  WARNING: Missing expected strengths: {missing}")
                all_pass = False
            else:
                print(f"  PASS: All expected strengths inferred")

        if len(recs) == 0:
            print(f"  WARNING: No recommendations generated")
            all_pass = False
        else:
            print(f"  PASS: {len(recs)} recommendations generated")

    print(f"\n{'='*60}")
    if all_pass:
        print("All persona tests passed!")
    else:
        print("Some persona tests had warnings — review above.")
    return all_pass


if __name__ == "__main__":
    success = test_all()
    sys.exit(0 if success else 1)
