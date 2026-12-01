"""Conservative medicine matching: never infer equivalence from similarity alone."""

import re
from dataclasses import asdict, dataclass


@dataclass
class MedicineSpec:
    ingredient: str
    strength: str | None
    form: str | None
    release: str | None


FORMS = {
    "tablet": ("tablet", "tablets", "tab"),
    "capsule": ("capsule", "capsules", "cap"),
    "syrup": ("syrup",),
    "injection": ("injection", "injectable"),
    "cream": ("cream",),
    "ointment": ("ointment",),
}

RELEASES = {
    "immediate": ("immediate release", "immediate-release", "ir"),
    "extended": ("extended release", "extended-release", "er", "xr"),
    "sustained": ("sustained release", "sustained-release", "sr"),
    "delayed": ("delayed release", "delayed-release", "dr"),
}


def _find_term(text: str, terms: dict[str, tuple[str, ...]]) -> str | None:
    text = text.lower()
    for canonical, variants in terms.items():
        for variant in variants:
            if re.search(rf"(?<!\w){re.escape(variant)}(?!\w)", text):
                return canonical
    return None


def parse_medicine_query(query: str) -> MedicineSpec:
    """Extract explicit attributes from a medicine query."""
    text = query.lower().strip()

    strength_match = re.search(r"\b(\d+(?:\.\d+)?)\s*(mcg|μg|mg|g)\b", text)
    strength = None
    if strength_match:
        value, unit = strength_match.groups()
        strength = f"{value}{unit.replace('μg', 'mcg')}"

    # Remove strength and common generic-search words before identifying ingredient.
    ingredient = re.sub(r"\b\d+(?:\.\d+)?\s*(?:mcg|μg|mg|g)\b", "", text)
    ingredient = re.sub(
        r"\b(generic|medicine|drug|tablet|tablets|capsule|capsules)\b",
        "",
        ingredient,
    )
    ingredient = re.sub(r"\s+", " ", ingredient).strip()

    return MedicineSpec(
        ingredient=ingredient,
        strength=strength,
        form=_find_term(text, FORMS),
        release=_find_term(text, RELEASES),
    )


def match_medicine(query: str, candidate_text: str) -> dict:
    """Match against individual text lines, not an entire multi-row document chunk."""
    requested = parse_medicine_query(query)

    if not requested.ingredient:
        return {"status": "no_verified_match", "reason": "Medicine name not found"}

    lines = [
        re.sub(r"\s+", " ", line).strip(" |")
        for line in re.split(r"(?:\n|<br\s*/?>)", candidate_text, flags=re.I)
        if line.strip()
    ]

    matches = []
    for line in lines:
        normalized = line.lower()

        if not re.search(
            rf"(?<!\w){re.escape(requested.ingredient)}(?!\w)",
            normalized,
        ):
            continue

        candidate = parse_medicine_query(line)

        checks = {
            "ingredient": True,
            "strength": (requested.strength is None or candidate.strength == requested.strength),
            "form": requested.form is None or candidate.form == requested.form,
            "release": (requested.release is None or candidate.release == requested.release),
        }

        if all(checks.values()):
            status = "exact_match"
        elif checks["ingredient"]:
            status = "partial_match"
        else:
            status = "no_verified_match"

        matches.append(
            {
                "status": status,
                "checks": checks,
                "requested": asdict(requested),
                "evidence": line,
            }
        )

    if not matches:
        return {
            "status": "no_verified_match",
            "reason": "No individual text line contains the requested ingredient",
            "requested": asdict(requested),
        }

    # Prefer exact matches; otherwise return the first partial match.
    matches.sort(key=lambda item: item["status"] != "exact_match")
    return matches[0]
