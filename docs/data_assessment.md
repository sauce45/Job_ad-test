# Data Assessment: Tesco Job Adverts XLS

## Source File
- **File**: `UK46081237_open_2026-03-12.xlsx`
- **Sheet**: "Search report" (single sheet)
- **Total rows**: 29,440
- **Unique Job IDs**: 29,440

## Column Inventory

| Column | Null Count | Null % | Useful for MVP? |
|--------|-----------|--------|-----------------|
| Name | 0 | 0% | No (same as Job title) |
| Job ID | 0 | 0% | Yes (provenance) |
| Job title | 547 | 2% | Yes (primary field) |
| Job title (Internal only) | 6,663 | 23% | No (too sparse) |
| What is in it for you | 1,997 | 7% | No (boilerplate) |
| About the role | 5,024 | 17% | Yes (role description) |
| About the role (Internal only) | 11,647 | 40% | No (too sparse) |
| You will be responsible for | 2,538 | 9% | Yes (responsibilities) |
| You will need | 4,341 | 15% | Yes (requirements/skills) |
| About us | 3,896 | 13% | No (boilerplate — only 94 unique values) |
| Linked people | 0 | 0% | No (applicant count) |
| Days open | 0 | 0% | No (not relevant to matching) |

## Key Findings

### Massive duplication
- 29,440 rows but only **8,873 unique titles**
- Top title "One Stop - Customer Service Assistant" appears **2,583 times**
- Most duplicates are the same role posted across multiple locations

### Non-English content (~10%)
- ~2,854 titles contain Hungarian, Czech, or Slovak characters
- Examples: "Bolti eladó" (236x), "Megfelelőségi munkatárs" (203x)
- These should be filtered out for an English-language MVP

### Boilerplate fields
- "About us": Only 94 unique values across 29K rows — company/division descriptions
- "What is in it for you": Only 460 unique values — standard benefits text
- Neither field contains role-specific information useful for matching

### No location column
- Location is not a standalone field
- Sometimes embedded in title (e.g., "Shift Manager - Birmingham")
- Not reliable enough to extract for MVP

## Fields That Power the MVP

1. **Job title** — normalize, deduplicate, classify
2. **About the role** — primary role description (available for 83% of rows)
3. **You will be responsible for** — responsibilities (available for 91%)
4. **You will need** — requirements and skills (available for 85%)
5. **Job ID** — provenance tracking

## Recommended Pipeline

1. Filter out non-English rows (~2,854 rows)
2. Drop rows with no Job title (~547 rows)
3. Normalize titles (case, punctuation, prefixes like "Secondment -")
4. Group by normalized title
5. For each group, select the row with the richest text content
6. Target: ~500-1,000 unique role archetypes for enrichment
