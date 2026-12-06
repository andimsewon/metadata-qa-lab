"""The demonstration use-case taxonomy: two levels, areas and narrow labels."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from . import DataError
from .io import load_json


@dataclass(frozen=True)
class Taxonomy:
    version: str
    max_labels: int
    areas: dict[str, list[str]]  # area -> narrow labels, in file order

    @property
    def narrow_labels(self) -> set[str]:
        return {label for labels in self.areas.values() for label in labels}

    def is_area(self, label: str) -> bool:
        return label in self.areas

    def is_known(self, label: str) -> bool:
        return label in self.areas or label in self.narrow_labels

    def area_of(self, label: str) -> str | None:
        for area, labels in self.areas.items():
            if label in labels:
                return area
        return None

    def flat_list(self) -> str:
        """All labels, one per line, without hierarchy (used by demo_v1)."""
        return "\n".join(label for labels in self.areas.values() for label in labels)

    def area_map(self) -> str:
        """Areas with their narrow labels (used by demo_v2)."""
        lines = []
        for area, labels in self.areas.items():
            lines.append(f"{area}: " + "; ".join(labels))
        return "\n".join(lines)


def load_taxonomy(path: Path) -> Taxonomy:
    data = load_json(path, "taxonomy")
    try:
        areas = {
            entry["area"]: [item["label"] for item in entry["labels"]]
            for entry in data["areas"]
        }
        version = data["version"]
        max_labels = int(data["selection"]["max_labels"])
    except (KeyError, TypeError, ValueError) as exc:
        raise DataError(f"taxonomy has an unexpected structure ({path}): {exc}") from exc
    seen: set[str] = set()
    for area, labels in areas.items():
        if not labels:
            raise DataError(f"taxonomy area has no labels: {area}")
        for label in [area, *labels]:
            if label in seen:
                raise DataError(f"taxonomy label appears twice: {label}")
            seen.add(label)
    return Taxonomy(version=version, max_labels=max_labels, areas=areas)
