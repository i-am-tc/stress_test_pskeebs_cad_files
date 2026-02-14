from src.splitter.models import HoleData


class TestHoleDataCreation:
    def test_hole_data_has_all_properties(self):
        hole = HoleData(id=1, diameter=3.84, x=-48.87, y=-6.03)
        assert hole.id == 1
        assert hole.diameter == 3.84
        assert hole.x == -48.87
        assert hole.y == -6.03

    def test_hole_data_with_different_values(self):
        hole = HoleData(id=100, diameter=5.0, x=10.5, y=-20.3)
        assert hole.id == 100
        assert hole.diameter == 5.0
        assert hole.x == 10.5
        assert hole.y == -20.3


class TestHoleDataValidity:
    def test_valid_diameter_returns_true(self):
        hole = HoleData(id=1, diameter=3.0, x=0, y=0)
        assert hole.is_valid is True

    def test_invalid_diameter_returns_false(self):
        hole = HoleData(id=1, diameter=100.0, x=0, y=0)
        assert hole.is_valid is False

    def test_boundary_check_at_49_99_returns_true(self):
        hole = HoleData(id=1, diameter=49.99, x=0, y=0)
        assert hole.is_valid is True

    def test_boundary_check_at_50_0_returns_false(self):
        hole = HoleData(id=1, diameter=50.0, x=0, y=0)
        assert hole.is_valid is False

    def test_validity_independent_of_position(self):
        hole_left = HoleData(id=1, diameter=3.0, x=-50.0, y=10.0)
        hole_right = HoleData(id=2, diameter=3.0, x=50.0, y=-10.0)
        assert hole_left.is_valid is True
        assert hole_right.is_valid is True

    def test_corrupted_extreme_diameter(self):
        hole = HoleData(id=28, diameter=12083572.0, x=43.41, y=-6041795.0)
        assert hole.is_valid is False
