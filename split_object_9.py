#!/usr/bin/env python3
"""Split object_9.scad into left and right parts."""

import logging
import sys
from pathlib import Path

from src.splitter.parser import HoleParser
from src.splitter.splitter import SpatialSplitter
from src.splitter.writer import SCADWriter

logger = logging.getLogger(__name__)

SOURCE_FILE = Path("openscad/object_9.scad")
LEFT_FILE = Path("openscad/object_9_left.scad")
RIGHT_FILE = Path("openscad/object_9_right.scad")
MARGIN = 5.0


def calculate_dimensions(holes, margin: float = MARGIN):
    if not holes:
        return 0.0, 0.0
    min_x = min(h.x for h in holes)
    max_x = max(h.x for h in holes)
    min_y = min(h.y for h in holes)
    max_y = max(h.y for h in holes)
    length = round(max_x - min_x + 2 * margin, 2)
    width = round(max_y - min_y + 2 * margin, 2)
    return length, width


def main():
    logging.basicConfig(level=logging.INFO, format="%(message)s")

    print(f"Reading source: {SOURCE_FILE}")
    holes = HoleParser.parse_scad(SOURCE_FILE)
    print(f"  Total holes: {len(holes)}")

    print(f"\nSplitting at X=0, filtering diameter >= 50mm")
    splitter = SpatialSplitter(split_x=0.0, max_diameter=50.0)
    result = splitter.split(holes)
    print(f"  Left holes: {len(result.left)}")
    print(f"  Right holes: {len(result.right)}")
    print(f"  Excluded (corrupted): {len(result.excluded)}")

    print(f"\nGenerating {LEFT_FILE}")
    left_length, left_width = calculate_dimensions(result.left)
    SCADWriter.write(LEFT_FILE, "object_9_left", result.left, left_length, left_width)
    print(f"  Dimensions: {left_length} x {left_width} mm")
    print(f"  Holes: {len(result.left)}")

    print(f"\nGenerating {RIGHT_FILE}")
    right_length, right_width = calculate_dimensions(result.right)
    SCADWriter.write(
        RIGHT_FILE, "object_9_right", result.right, right_length, right_width
    )
    print(f"  Dimensions: {right_length} x {right_width} mm")
    print(f"  Holes: {len(result.right)}")

    print("\nDone!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
