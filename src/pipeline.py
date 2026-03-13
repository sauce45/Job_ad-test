"""
Data pipeline: ingest XLS → filter → clean → deduplicate → output role archetypes.
"""

import json
import re
import unicodedata
from pathlib import Path
from collections import defaultdict

import openpyxl


RAW_XLS = Path(__file__).parent.parent / "data" / "raw" / "UK46081237_open_2026-03-12.xlsx"
OUTPUT_DIR = Path(__file__).parent.parent / "data" / "processed"

# Columns we care about (0-indexed)
COL_JOB_ID = 1
COL_TITLE = 2
COL_ABOUT_ROLE = 5
COL_RESPONSIBILITIES = 7
COL_REQUIREMENTS = 8

# Non-ASCII chars common in Hungarian/Czech/Slovak but not English
NON_ENGLISH_PATTERN = re.compile(r"[áéíóöőúüűčďěňřšťžąćęłńśźżâãäåæçèêëìîïñòôõùûý]", re.IGNORECASE)

# Boilerplate patterns commonly found in role descriptions
BOILERPLATE_PATTERNS = [
    re.compile(r"(?:We are|Tesco is) committed to.*?(?:\.|$)", re.IGNORECASE | re.DOTALL),
    re.compile(r"(?:About Tesco|About us).*?(?:\n\n|$)", re.IGNORECASE | re.DOTALL),
    re.compile(r"Diversity.*?inclusion.*?(?:\.|$)", re.IGNORECASE | re.DOTALL),
]

# Title normalization: remove common prefixes/suffixes
TITLE_STRIP_PATTERNS = [
    re.compile(r"^\(?\s*secondment\s*\)?\s*[-–—]\s*", re.IGNORECASE),
    re.compile(r"^\(?\s*internal\s*\)?\s*[-–—]\s*", re.IGNORECASE),
    re.compile(r"^\(?\s*fixed\s+term\s*\)?\s*[-–—]\s*", re.IGNORECASE),
    re.compile(r"\s*[-–—]\s*\d+\s*hours?\s*$", re.IGNORECASE),
    re.compile(r"\s*[-–—]\s*part\s+time\s*$", re.IGNORECASE),
    re.compile(r"\s*[-–—]\s*full\s+time\s*$", re.IGNORECASE),
    re.compile(r"\s*\(\s*\d+\s*hours?\s*\)\s*$", re.IGNORECASE),
    re.compile(r"\s*[-–—]\s*nights?\s*$", re.IGNORECASE),
    re.compile(r"\s*[-–—]\s*temporary\s*$", re.IGNORECASE),
]


def is_english(text: str) -> bool:
    """Heuristic: if >5% of characters are non-English diacritics, it's not English."""
    if not text:
        return True
    non_ascii = len(NON_ENGLISH_PATTERN.findall(text))
    alpha_chars = sum(1 for c in text if c.isalpha())
    if alpha_chars == 0:
        return True
    return (non_ascii / alpha_chars) < 0.05


def normalize_title(title: str) -> str:
    """Normalize a job title for grouping."""
    if not title:
        return ""
    t = title.strip()
    for pat in TITLE_STRIP_PATTERNS:
        t = pat.sub("", t)
    t = re.sub(r"\s+", " ", t).strip()
    # Normalize case: title case
    t = t.title()
    # Normalize unicode
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode("ascii")
    return t.strip()


def clean_text(text: str | None) -> str:
    """Clean a text field: strip boilerplate, normalize whitespace."""
    if not text:
        return ""
    t = str(text).strip()
    for pat in BOILERPLATE_PATTERNS:
        t = pat.sub("", t)
    # Normalize whitespace
    t = re.sub(r"\n{3,}", "\n\n", t)
    t = re.sub(r"[ \t]+", " ", t)
    return t.strip()


def text_richness(about: str, resp: str, reqs: str) -> int:
    """Score how rich the text content is for a row."""
    return len(about) + len(resp) + len(reqs)


def load_and_filter(xls_path: Path) -> list[dict]:
    """Load XLS, filter non-English and missing titles, return clean rows."""
    wb = openpyxl.load_workbook(str(xls_path), read_only=True)
    ws = wb["Search report"]

    rows = []
    skipped_lang = 0
    skipped_title = 0

    for row in ws.iter_rows(min_row=2, values_only=True):
        title = row[COL_TITLE]
        if not title or str(title).strip() == "":
            skipped_title += 1
            continue

        title_str = str(title).strip()
        if not is_english(title_str):
            skipped_lang += 1
            continue

        # Also check "About the role" for non-English
        about = str(row[COL_ABOUT_ROLE] or "")
        if about and not is_english(about):
            skipped_lang += 1
            continue

        rows.append({
            "job_id": row[COL_JOB_ID],
            "raw_title": title_str,
            "about_role": clean_text(row[COL_ABOUT_ROLE]),
            "responsibilities": clean_text(row[COL_RESPONSIBILITIES]),
            "requirements": clean_text(row[COL_REQUIREMENTS]),
        })

    wb.close()
    print(f"Loaded {len(rows)} English rows (skipped {skipped_lang} non-English, {skipped_title} missing titles)")
    return rows


def deduplicate(rows: list[dict]) -> list[dict]:
    """Group by normalized title, pick the richest row per group."""
    groups = defaultdict(list)
    for row in rows:
        norm = normalize_title(row["raw_title"])
        if norm:
            groups[norm].append(row)

    archetypes = []
    for norm_title, group in groups.items():
        # Pick the row with the most text content
        best = max(group, key=lambda r: text_richness(r["about_role"], r["responsibilities"], r["requirements"]))

        # Collect all unique raw titles and job IDs
        raw_titles = list(set(r["raw_title"] for r in group))
        job_ids = [r["job_id"] for r in group]

        archetypes.append({
            "normalized_title": norm_title,
            "raw_titles": raw_titles,
            "about_role": best["about_role"],
            "responsibilities": best["responsibilities"],
            "requirements": best["requirements"],
            "source_job_ids": job_ids,
            "source_count": len(group),
        })

    # Sort by source_count descending (most common roles first)
    archetypes.sort(key=lambda a: a["source_count"], reverse=True)
    print(f"Deduplicated to {len(archetypes)} role archetypes")
    return archetypes


def slugify(title: str) -> str:
    """Create a URL-safe slug from a title."""
    s = title.lower()
    s = re.sub(r"[^a-z0-9]+", "-", s)
    return s.strip("-")


def run_pipeline() -> list[dict]:
    """Run the full pipeline: load → filter → clean → deduplicate."""
    print("=== Tesco Career Coach Data Pipeline ===")
    print(f"Source: {RAW_XLS}")

    rows = load_and_filter(RAW_XLS)
    archetypes = deduplicate(rows)

    # Add role_id
    seen_ids = set()
    for arch in archetypes:
        base_id = slugify(arch["normalized_title"])
        rid = base_id
        counter = 1
        while rid in seen_ids:
            rid = f"{base_id}-{counter}"
            counter += 1
        seen_ids.add(rid)
        arch["role_id"] = rid

    # Save intermediate output
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUTPUT_DIR / "role_archetypes.json"
    with open(out_path, "w") as f:
        json.dump(archetypes, f, indent=2, default=str)
    print(f"Saved {len(archetypes)} archetypes to {out_path}")

    return archetypes


if __name__ == "__main__":
    archetypes = run_pipeline()
    print(f"\nTop 10 archetypes by frequency:")
    for a in archetypes[:10]:
        print(f"  [{a['source_count']:>5}] {a['normalized_title']}")
