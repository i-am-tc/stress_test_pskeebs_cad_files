from dataclasses import dataclass

from src.splitter.models import HoleData


@dataclass
class SplitResult:
    left: list[HoleData]
    right: list[HoleData]
    excluded: list[HoleData]


class SpatialSplitter:
    def __init__(self, split_x: float = 0.0, max_diameter: float = 50.0):
        self.split_x = split_x
        self.max_diameter = max_diameter

    def split(self, holes: list[HoleData]) -> SplitResult:
        left_raw: list[HoleData] = []
        right_raw: list[HoleData] = []
        excluded: list[HoleData] = []

        for hole in holes:
            if hole.diameter >= self.max_diameter:
                excluded.append(hole)
            elif hole.x < self.split_x:
                left_raw.append(hole)
            else:
                right_raw.append(hole)

        left = self._normalize_x(left_raw)
        right = self._normalize_x(right_raw)

        return SplitResult(left=left, right=right, excluded=excluded)

    def _normalize_x(self, holes: list[HoleData]) -> list[HoleData]:
        if not holes:
            return []
        min_x = min(h.x for h in holes)
        return [
            HoleData(
                id=h.id,
                diameter=h.diameter,
                x=round(h.x - min_x, 2),
                y=h.y,
            )
            for h in holes
        ]
