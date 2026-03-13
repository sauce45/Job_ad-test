"""
Role store: load enriched roles and provide query interface.
"""

import json
from pathlib import Path
from functools import lru_cache

DATA_PATH = Path(__file__).parent.parent / "data" / "processed" / "roles_enriched.json"


class RoleStore:
    def __init__(self, path: Path = DATA_PATH):
        with open(path) as f:
            self._roles = json.load(f)
        self._by_id = {r["role_id"]: r for r in self._roles}
        self._by_family = {}
        for r in self._roles:
            fam = r["role_family"]
            self._by_family.setdefault(fam, []).append(r)

    @property
    def roles(self) -> list[dict]:
        return self._roles

    def get(self, role_id: str) -> dict | None:
        return self._by_id.get(role_id)

    def get_by_family(self, family: str) -> list[dict]:
        return self._by_family.get(family, [])

    def families(self) -> list[str]:
        return sorted(self._by_family.keys())

    def search(self, query: str, limit: int = 20) -> list[dict]:
        """Simple text search across titles."""
        q = query.lower()
        results = []
        for r in self._roles:
            if q in r["normalized_title"].lower():
                results.append(r)
                if len(results) >= limit:
                    break
        return results


@lru_cache(maxsize=1)
def get_store() -> RoleStore:
    return RoleStore()
