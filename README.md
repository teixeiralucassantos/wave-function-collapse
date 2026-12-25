# wave-function-collapse

A procedural tile generator - built entirely from scratch -
implements the wave function collapse algorithm: starting from a
grid where every cell could still be any tile, it repeatedly picks
the most constrained cell, collapses it to one allowed tile, and
propagates that choice outward so every neighbor's options shrink
to only what's still compatible - until every cell holds exactly
one tile, or a contradiction is reached.

## Decisions worth knowing

- **The least-constrained-choice cell is collapsed first, not an
  arbitrary one**: collapsing the cell with the fewest remaining
  options commits to decisions while they're most informative,
  leaving the wide-open cells for later when there's more context
  to resolve them sensibly.
- **Propagation uses a work queue until nothing shrinks anymore,
  not just immediate neighbors**: removing an option can ripple
  arbitrarily far across the grid, so `_propagate` keeps processing
  until it reaches the fixed point where every cell is consistent
  with all its current neighbors.
- **A contradiction (a cell with zero options) is reported, not
  worked around**: it means the adjacency rules and choices so far
  are mutually unsatisfiable, and returning a grid that breaks its
  own rules would defeat the point of enforcing them.

### A real bug caught during testing

The first version only ran propagation *after* an explicit cell
choice during the main loop. A single-tile tileset whose own
adjacency rule forbids every neighbor is a contradiction baked
into the *initial* constraints - but every cell starts already
"collapsed" to that one tile (since there's only one tile to put
there), so the main loop found nothing left to choose and never
triggered propagation at all, silently returning an invalid grid
instead of raising. Caught by a test expecting
`WaveFunctionCollapseError` that instead got a normal result.
Fixed by running one propagation pass over every cell immediately
after initialization, before the main loop starts.

## Usage

```python
from wave_function_collapse import collapse

grid = collapse(width, height, tiles, adjacency, weights=weights)
```

## Tests

`pytest` (17 tests) plus an end-to-end demo: a 4-tile terrain
biome-order tileset generating natural-looking bands, with every
adjacency in the output independently re-verified against the rule.

- `test_strict_checkerboard_adjacency_always_produces_a_valid_checkerboard`
  is the strongest available correctness check - every adjacent
  pair in the final grid is independently re-verified against the
  raw adjacency rule across 10 random seeds, not just trusted
  because the algorithm finished without raising.
- `test_raises_for_a_tile_that_can_never_legally_be_adjacent_to_anything`
  is the regression test for the bug above.

## Known limitations

- Tiles are treated as plain identifiers with explicit per-direction
  adjacency sets; there's no support for tile rotation/reflection
  variants or weighted adjacency probabilities beyond overall tile
  selection weights.
- Contradiction recovery (backtracking to an earlier choice) isn't
  implemented - a contradiction simply raises rather than retrying
  with a different earlier decision.
