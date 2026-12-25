import random

import pytest

from wave_function_collapse import WaveFunctionCollapseError, collapse

CHECKERBOARD_ADJACENCY = {
    ("A", "N"): {"B"}, ("A", "S"): {"B"}, ("A", "E"): {"B"}, ("A", "W"): {"B"},
    ("B", "N"): {"A"}, ("B", "S"): {"A"}, ("B", "E"): {"A"}, ("B", "W"): {"A"},
}


class TestCollapse:
    @pytest.mark.parametrize("seed", range(10))
    def test_strict_checkerboard_adjacency_always_produces_a_valid_checkerboard(self, seed):
        """The strongest available correctness check: every
        adjacent pair in the final grid is independently
        re-verified against the raw adjacency rule, not just
        trusted because the algorithm finished without raising."""
        grid = collapse(8, 8, ["A", "B"], CHECKERBOARD_ADJACENCY, rng=random.Random(seed))
        for y in range(8):
            for x in range(8):
                if x + 1 < 8:
                    assert grid[y][x] != grid[y][x + 1]
                if y + 1 < 8:
                    assert grid[y][x] != grid[y + 1][x]

    def test_raises_for_a_tile_that_can_never_legally_be_adjacent_to_anything(self):
        """Regression test for a real bug: propagation originally
        only ran after an explicit cell choice, so a contradiction
        already present in the initial constraints (a single tile
        whose adjacency rule forbids every neighbor) went
        undetected because every cell started pre-collapsed to
        that one tile and the main loop never had anything left to
        choose."""
        bad_adjacency = {
            ("A", "N"): set(), ("A", "S"): set(), ("A", "E"): set(), ("A", "W"): set(),
        }
        with pytest.raises(WaveFunctionCollapseError):
            collapse(3, 3, ["A"], bad_adjacency, rng=random.Random(1))

    def test_a_single_cell_grid_collapses_to_one_of_the_allowed_tiles(self):
        grid = collapse(1, 1, ["X", "Y"], {}, rng=random.Random(2))
        assert grid in ([["X"]], [["Y"]])

    @pytest.mark.parametrize("seed", range(5))
    def test_loose_adjacency_always_succeeds_with_a_full_valid_grid(self, seed):
        grid = collapse(6, 6, ["X", "Y", "Z"], {}, rng=random.Random(seed))
        assert len(grid) == 6
        assert all(len(row) == 6 for row in grid)
        assert all(cell in ("X", "Y", "Z") for row in grid for cell in row)
