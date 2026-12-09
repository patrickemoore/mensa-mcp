"""Small text helpers shared by both providers."""

from __future__ import annotations

import re

_FOLD = str.maketrans({"ä": "ae", "ö": "oe", "ü": "ue", "é": "e", "è": "e", "à": "a"})


def slug(name: str) -> str:
    """``name`` as a lower-case id: 'food&lab' becomes 'food-lab', 'Hönggerberg' 'hoenggerberg'."""
    return re.sub(r"[^a-z0-9]+", "-", name.lower().translate(_FOLD)).strip("-")
