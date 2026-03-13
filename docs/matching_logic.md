# Matching Logic: Tesco Career Coach MVP

## Overview

The recommendation engine uses transparent, explainable scoring — no black-box ranking. Every suggestion comes with a rationale tied to specific user strengths and role attributes.

## Scoring Components

### 1. Dimension Similarity (60% weight)
Cosine similarity between user preference vector and role dimension vector:
- User vector: [people_facing_pref, operational_pref, analytical_pref, leadership_pref]
- Role vector: [people_facing, operational, analytical, leadership]

Score = dot(user, role) / (|user| * |role|)

### 2. Skill Overlap (40% weight)
Jaccard-like overlap between user's inferred strengths and role's required skills:
- Score = |intersection| / |user_strengths|
- Matched skills are surfaced in the recommendation explanation

### 3. Boosts
- Family match (user experience maps to role family): 1.2x
- Seniority match: 1.1x
- Popular role (>10 source postings): 1.05x

## Categorization

| Category | Criteria |
|----------|----------|
| best_fit | Family match AND seniority match AND combined score > 0.4 |
| adjacent | Family match OR (seniority match AND score > 0.3) |
| future_path | Everything else above threshold |

## Output Structure

Each recommendation includes:
- Role title and family
- Category (best_fit / adjacent / future_path)
- Confidence label (high / medium / low)
- Numeric score
- Human-readable rationale
- Matched strengths
- "Why it fits" explanation

## Result Limits
- Up to 5 best-fit roles
- Up to 5 adjacent roles
- Up to 5 future-path roles
- Maximum 15 total recommendations

## Career Paths
Pre-defined career ladders per role family (not data-derived). These show typical progression routes at Tesco, labelled as "typical paths" rather than guaranteed trajectories.
