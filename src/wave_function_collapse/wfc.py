"""A procedural tile generator - built from scratch - implements
the wave function collapse algorithm: starting from a grid where
every cell could still be any tile, it repeatedly picks the most
constrained cell, collapses it to one allowed tile, and propagates
that choice outward so every neighbor's own options shrink to only
what's still compatible - until every cell holds exactly one tile,
or a contradiction (a cell with zero options) is reached.

## Why the least-constrained-choice cell is collapsed first, not
an arbitrary one

Collapsing the cell with the fewest remaining options first means
committing to decisions while they're still most constrained - and
therefore most informative to lock in early, since there's little
room for that cell's outcome to go differently. Collapsing a wide-
open cell first would commit to a choice almost at random while
leaving the genuinely tricky, nearly-contradictory cells for later,
when there's less context left to resolve them sensibly.

## Why propagation uses a queue that keeps processing until no
cell's options shrink anymore, not just the immediate neighbors

Removing an option from one cell can make a neighbor's option
invalid, which can in turn invalidate one of *that* neighbor's own
neighbors, rippling arbitrarily far across the grid. `_propagate`
keeps a work queue and only stops once no cell in the queue
produces any further narrowing - which is exactly the fixed point
where every cell's possibilities are consistent with every one of
its current neighbors' possibilities.

## Why a contradiction (a cell left with zero options) is reported
rather than silently worked around

A cell reaching zero possible tiles means the adjacency rules and
the choices made so far are mutually unsatisfiable from this point
- there is no tile that could legally go there. Silently picking
something anyway would violate the very adjacency constraints the
algorithm exists to enforce, so `collapse` reports this as failure
rather than returning a grid that breaks its own rules.
"""

from __future__ import annotations

import random
from collections import deque

__all__ = ["collapse", "WaveFunctionCollapseError"]

_DIRECTIONS = {
    "N": (0, -1),
    "S": (0, 1),
    "E": (1, 0),
    "W": (-1, 0),
}
_OPPOSITE = {"N": "S", "S": "N", "E": "W", "W": "E"}


class WaveFunctionCollapseError(Exception):
    """Raised when a cell is left with zero possible tiles."""


def _compatible(adjacency, tile, direction, other_tile):
    allowed = adjacency.get((tile, direction))
    return allowed is None or other_tile in allowed


def _propagate(grid, width, height, adjacency, start_cells):
    queue = deque(start_cells)
    in_queue = set(start_cells)

    while queue:
        x, y = queue.popleft()
        in_queue.discard((x, y))

        for direction, (dx, dy) in _DIRECTIONS.items():
            nx, ny = x + dx, y + dy
            if not (0 <= nx < width and 0 <= ny < height):
                continue

            neighbor_options = grid[ny][nx]
            current_options = grid[y][x]

            still_valid = {
                option
                for option in neighbor_options
                if any(
                    _compatible(adjacency, option, _OPPOSITE[direction], tile)
                    for tile in current_options
                )
            }

            if not still_valid:
                raise WaveFunctionCollapseError(f"contradiction at cell ({nx}, {ny})")

            if still_valid != neighbor_options:
                grid[ny][nx] = still_valid
                if (nx, ny) not in in_queue:
                    queue.append((nx, ny))
                    in_queue.add((nx, ny))


def collapse(width, height, tiles, adjacency, weights=None, rng=None):
    """Runs wave function collapse over a `width` x `height` grid.
    `tiles` is the full set of tile identifiers; `adjacency` maps
    `(tile, direction)` to the set of tiles allowed in that
    direction (`"N"`, `"S"`, `"E"`, `"W"`) from it; missing entries
    mean "anything is allowed" in that direction. Returns a grid of
    the single chosen tile per cell. Raises `WaveFunctionCollapseError`
    on contradiction."""
    rng = rng or random.Random()
    weights = weights or {tile: 1 for tile in tiles}
    grid = [[set(tiles) for _ in range(width)] for _ in range(height)]
    _propagate(
        grid, width, height, adjacency,
        [(x, y) for y in range(height) for x in range(width)],
    )

    while True:
        uncollapsed = [
            (x, y)
            for y in range(height)
            for x in range(width)
            if len(grid[y][x]) > 1
        ]
        if not uncollapsed:
            break

        min_options = min(len(grid[y][x]) for x, y in uncollapsed)
        candidates = [(x, y) for x, y in uncollapsed if len(grid[y][x]) == min_options]
        x, y = rng.choice(candidates)

        options = list(grid[y][x])
        option_weights = [weights.get(tile, 1) for tile in options]
        chosen = rng.choices(options, weights=option_weights)[0]
        grid[y][x] = {chosen}

        _propagate(grid, width, height, adjacency, [(x, y)])

    return [[next(iter(grid[y][x])) for x in range(width)] for y in range(height)]
