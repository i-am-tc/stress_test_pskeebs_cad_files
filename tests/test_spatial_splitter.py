import pytest

from src.splitter.models import HoleData
from src.splitter.splitter import SpatialSplitter, SplitResult


class TestSpatialSplitter:
    def test_classify_left(self):
        hole = HoleData(id=1, diameter=3.0, x=-50.0, y=10.0)
        splitter = SpatialSplitter()
        result = splitter.split([hole])
        assert len(result.left) == 1
        assert result.left[0].id == 1

    def test_classify_right(self):
        hole = HoleData(id=1, diameter=3.0, x=50.0, y=10.0)
        splitter = SpatialSplitter()
        result = splitter.split([hole])
        assert len(result.right) == 1
        assert result.right[0].id == 1

    def test_boundary_at_x_zero_goes_right(self):
        hole = HoleData(id=1, diameter=3.0, x=0.0, y=10.0)
        splitter = SpatialSplitter()
        result = splitter.split([hole])
        assert len(result.right) == 1
        assert len(result.left) == 0

    def test_filter_corrupted_holes(self):
        valid_hole = HoleData(id=1, diameter=3.0, x=-10.0, y=5.0)
        invalid_hole = HoleData(id=2, diameter=100.0, x=10.0, y=5.0)
        splitter = SpatialSplitter()
        result = splitter.split([valid_hole, invalid_hole])
        assert len(result.left) == 1
        assert len(result.excluded) == 1
        assert result.excluded[0].id == 2

    def test_normalize_left_coordinates(self):
        holes = [
            HoleData(id=1, diameter=3.0, x=-50.0, y=10.0),
            HoleData(id=2, diameter=3.0, x=-30.0, y=10.0),
        ]
        splitter = SpatialSplitter()
        result = splitter.split(holes)
        assert result.left[0].x == 0.0
        assert result.left[1].x == 20.0

    def test_return_counts(self):
        holes = []
        for i in range(50):
            holes.append(HoleData(id=i, diameter=3.0, x=-50.0 + i, y=0.0))
        for i in range(50, 95):
            holes.append(HoleData(id=i, diameter=3.0, x=float(i), y=0.0))
        for i in range(95, 100):
            holes.append(HoleData(id=i, diameter=100.0, x=float(i), y=0.0))
        splitter = SpatialSplitter()
        result = splitter.split(holes)
        assert len(result.left) == 50
        assert len(result.right) == 45
        assert len(result.excluded) == 5

    def test_custom_split_threshold(self):
        hole_left = HoleData(id=1, diameter=3.0, x=-5.0, y=0.0)
        hole_right = HoleData(id=2, diameter=3.0, x=5.0, y=0.0)
        splitter = SpatialSplitter(split_x=0.0)
        result = splitter.split([hole_left, hole_right])
        assert len(result.left) == 1
        assert len(result.right) == 1

    def test_custom_max_diameter(self):
        hole = HoleData(id=1, diameter=60.0, x=10.0, y=0.0)
        splitter = SpatialSplitter(max_diameter=100.0)
        result = splitter.split([hole])
        assert len(result.right) == 1
        assert len(result.excluded) == 0

    def test_empty_input(self):
        splitter = SpatialSplitter()
        result = splitter.split([])
        assert len(result.left) == 0
        assert len(result.right) == 0
        assert len(result.excluded) == 0
