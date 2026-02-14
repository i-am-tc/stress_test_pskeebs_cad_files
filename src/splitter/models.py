from dataclasses import dataclass


@dataclass
class HoleData:
    id: int
    diameter: float
    x: float
    y: float

    @property
    def is_valid(self) -> bool:
        return self.diameter < 50.0
