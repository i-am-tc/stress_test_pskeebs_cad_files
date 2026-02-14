import logging
import re
from pathlib import Path

from src.splitter.models import HoleData

logger = logging.getLogger(__name__)


class HoleParser:
    PATTERN_DIAMETER = re.compile(r"hole_(\d+)_diameter\s*=\s*([\d.-]+);")
    PATTERN_X = re.compile(r"hole_(\d+)_x\s*=\s*([\d.-]+);")
    PATTERN_Y = re.compile(r"hole_(\d+)_y\s*=\s*([\d.-]+);")

    @classmethod
    def parse_scad(cls, filepath: Path) -> list[HoleData]:
        content = filepath.read_text()
        diameters = cls._extract_values(content, cls.PATTERN_DIAMETER)
        x_coords = cls._extract_values(content, cls.PATTERN_X)
        y_coords = cls._extract_values(content, cls.PATTERN_Y)

        all_ids = set(diameters.keys()) | set(x_coords.keys()) | set(y_coords.keys())
        holes = []
        for hole_id in all_ids:
            if hole_id in diameters and hole_id in x_coords and hole_id in y_coords:
                holes.append(
                    HoleData(
                        id=hole_id,
                        diameter=diameters[hole_id],
                        x=x_coords[hole_id],
                        y=y_coords[hole_id],
                    )
                )

        holes.sort(key=lambda h: h.id)
        logger.info("Parsed %d holes from %s", len(holes), filepath.name)
        return holes

    @classmethod
    def _extract_values(cls, content: str, pattern: re.Pattern) -> dict[int, float]:
        values = {}
        for match in pattern.finditer(content):
            hole_id = int(match.group(1))
            value = float(match.group(2))
            values[hole_id] = value
        return values
