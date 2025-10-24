"""Core Tetris game logic."""
from typing import List, Tuple, Set, Optional

try:
    from tetris_evolution.tetris.constants import SHAPES, COLS, ROWS, SHAPE_SEQUENCE
except ImportError:
    from .constants import SHAPES, COLS, ROWS, SHAPE_SEQUENCE


def legal_x(shape: str, rot: int, x_off: int, cols: int = COLS) -> bool:
    """
    True if every square of (shape, rot) lies in 0 … cols-1 after x_off.
    """
    for dx, _ in SHAPES[shape][rot]:
        if not (0 <= x_off + dx < cols):
            return False
    return True


class Board:
    """Represents a Tetris game board."""

    def __init__(self, cols: int = COLS, rows: int = ROWS):
        """Initialize a new game board with given dimensions."""
        self.cols: int = cols
        self.rows: int = rows
        self.filled: Set[Tuple[int, int]] = set()
        self.game_over: bool = False

    def _fits(self, shape: str, rot: int, ox: int, oy: int) -> bool:
        """True if piece is within walls/floor and not colliding."""
        for dx, dy in SHAPES[shape][rot]:
            x, y = dx + ox, dy + oy
            if x < 0 or x >= self.cols:
                return False
            if y >= self.rows:
                return False
            if (x, y) in self.filled:
                return False
        return True

    def drop(self, shape: str, rot: int, ox: int) -> None:
        """Drop the piece straight down until blocked, then lock it."""
        if not legal_x(shape, rot, ox, self.cols) or self.game_over:
            return
        y = -5
        while self._fits(shape, rot, ox, y + 1):
            y += 1
        for dx, dy in SHAPES[shape][rot]:
            pos = (ox + dx, y + dy)
            self.filled.add(pos)
            if y + dy <= 0:
                self.game_over = True

    def score(self) -> int:
        rows = self.rows
        cols = self.cols

        row_counts = [0] * rows
        filled_cells_weighted = 0
        full_rows_weighted = 0
        full_rows_bottom = 0
        holes = 0
        deep_holes = 0

        weight_row = lambda y: 10 ** y  
        for (x, y) in self.filled:
            if 0 <= y < rows:
                filled_cells_weighted += weight_row(y)

        for y in range(rows):
            if row_counts[y] == cols:
                full_rows_weighted += weight_row(y)
                if y >= rows - 6:
                    full_rows_bottom += 1

        for (x, y) in self.filled:
            if 0 <= y < rows:
                row_counts[y] += 1

        heights = [0] * cols
        for (x, y) in self.filled:
            if y + 1 > heights[x]:
                heights[x] = y + 1
        aggregate_height = sum(heights)

        for x in range(cols):
            column_filled = sorted([y for (cx, y) in self.filled if cx == x])
            if not column_filled:
                continue
            min_filled_y = column_filled[0]
            max_filled_y = column_filled[-1]
            for y in range(min_filled_y, max_filled_y):
                if (x, y) not in self.filled:
                    holes += (y + 1) * 2
        for x in range(cols):
            column_filled = sorted([y for (cx, y) in self.filled if cx == x])
            if not column_filled:
                continue
            min_filled_y = column_filled[0]
            max_filled_y = column_filled[-1]
            y = min_filled_y
            while y < max_filled_y:
                if (x, y) not in self.filled:
                    depth = 0
                    depth_weighted = 0
                    while y < max_filled_y and (x, y) not in self.filled:
                        depth += 1
                        depth_weighted += (y + 1) * 3
                        y += 1
                    deep_holes += depth_weighted * depth
                else:
                    y += 1

        bumpiness = 0
        for i in range(cols - 1):
            bumpiness += abs(heights[i] - heights[i + 1])

        MAX_HEIGHT_THRESHOLD = 15
        height_penalty = 0
        for h in heights:
            if h > MAX_HEIGHT_THRESHOLD:
                height_penalty += (h - MAX_HEIGHT_THRESHOLD) ** 2

        WEIGHT_FULL_ROW = 1500
        WEIGHT_FULL_ROW_BOTTOM = 2200
        WEIGHT_HOLES = 400
        WEIGHT_DEEP_HOLES = 600    
        WEIGHT_AGGREGATE_HEIGHT = 15
        WEIGHT_BUMPINESS = 30
        WEIGHT_FILLED_CELLS = 10
        WEIGHT_HEIGHT_PENALTY = 50

        score = 0
        score += full_rows_weighted * WEIGHT_FULL_ROW
        score += full_rows_bottom * WEIGHT_FULL_ROW_BOTTOM
        score += filled_cells_weighted * WEIGHT_FILLED_CELLS
        score -= holes * WEIGHT_HOLES
        score -= deep_holes * WEIGHT_DEEP_HOLES
        score -= aggregate_height * WEIGHT_AGGREGATE_HEIGHT
        score -= bumpiness * WEIGHT_BUMPINESS
        score -= height_penalty * WEIGHT_HEIGHT_PENALTY

        print(f"Score: full_rows_bottom={full_rows_bottom}, holes={holes}, deep_holes={deep_holes}, height={aggregate_height}, bumpiness={bumpiness}, height_penalty={height_penalty}, total={score}")

        return score




    def play_sequence(self,
                      placements: List[Tuple[int, int]],
                      seq: List[str] = SHAPE_SEQUENCE) -> int:
        """Return score after dropping every (rot,x) on the shape list."""
        b = Board(self.cols, self.rows)
        for (rot, x), shp in zip(placements, seq):
            if b.game_over:
                break
            b.drop(shp, rot % len(SHAPES[shp]), x)
        return b.score()
