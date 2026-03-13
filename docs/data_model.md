# Data Model: Tesco Career Coach MVP

## Enriched Role (one per role archetype)

| Field | Type | Description |
|-------|------|-------------|
| role_id | string | Unique identifier (slugified normalized title) |
| raw_titles | string[] | Original titles from source data |
| normalized_title | string | Cleaned, standardized title |
| role_family | enum | Retail, Cafe, Logistics, Tech, Corporate, Finance, HR, Marketing, Operations, Pharmacy, Other |
| seniority | enum | Entry, Mid, Senior, Lead, Manager |
| description | string | Cleaned role description (best from group) |
| responsibilities | string[] | Key responsibilities extracted |
| requirements | string[] | Key requirements extracted |
| skills | string[] | Core skills for this role |
| transferable_skills | string[] | Skills transferable to/from other roles |
| people_facing | float | 0-1 score: customer/team interaction level |
| operational | float | 0-1 score: logistics, process, physical work |
| analytical | float | 0-1 score: data, digital, problem-solving |
| leadership | float | 0-1 score: management, team leading |
| career_change_friendly | boolean | Accessible to career changers |
| adjacent_role_ids | string[] | Similar roles by skills overlap |
| career_ladder | string | Reference to role family career ladder |
| source_job_ids | number[] | Original Job IDs for provenance |
| source_count | number | How many source postings this represents |

## User Profile (built from chat conversation)

| Field | Type | Description |
|-------|------|-------------|
| session_id | string | Chat session identifier |
| work_type_pref | string | Preferred work type from options |
| experience_area | string | Current/recent experience area |
| goal | enum | stability, progression, flexibility, learning, better_fit |
| people_facing_pref | float | 0-1 preference for people-facing work |
| operational_pref | float | 0-1 preference for operational work |
| analytical_pref | float | 0-1 preference for analytical work |
| leadership_pref | float | 0-1 preference for leadership |
| change_appetite | enum | similar, adjacent, stretch |
| inferred_strengths | string[] | Strengths inferred from conversation |

## Recommendation

| Field | Type | Description |
|-------|------|-------------|
| role_id | string | Reference to enriched role |
| normalized_title | string | Role title |
| category | enum | best_fit, adjacent, future_path |
| confidence | enum | high, medium, low |
| score | float | Match score (0-1) |
| rationale | string | Why this role was suggested |
| matched_strengths | string[] | User strengths that match this role |
| why_it_fits | string | Plain-language explanation |

## Career Path

| Field | Type | Description |
|-------|------|-------------|
| family | string | Role family name |
| path_name | string | Career ladder name |
| steps | object[] | Ordered list of {role_id, title, seniority, description} |
| description | string | What this career path involves |
