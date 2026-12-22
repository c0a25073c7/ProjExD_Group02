"""4色の組ぷよを積み、固定ごとに1回だけ同色の集まりを消す盤面。"""

import random
from operator import itemgetter

import pygame as pg

import settings as cfg
from core.board_base import BoardBase
from features import puyo_ext

Point = tuple[int, int]


class PuyoBoard(BoardBase):
    """組ぷよの分離落下、固定、単発の4連結消去を扱う。"""

    def __init__(self) -> None:
        """6列12行の盤面を用意する。"""
        super().__init__(*cfg.PUYO_GRID)

    def reset(self) -> None:
        """盤面と直前の固定時の消去記録を初期化する。"""
        self.last_clear_groups: list[set[Point]] = []
        self.last_cleared = 0
        super().reset()

    def _make_piece(self) -> None:
        """軸とその上の子の色をそれぞれ独立に選ぶ。"""
        self.piece = [(0, 0, random.randint(1, 4)),
                      (0, -1, random.randint(1, 4))]

    def _fix(self) -> int:
        """分離落下と固定の後、1回分の消去結果を担当1に渡す。"""
        ordered = sorted(self.piece, key=itemgetter(1), reverse=True)
        for ox, oy, color in ordered:
            x, y = self.x + ox, self.y + oy
            while y + 1 < self.rows and not self.grid[y + 1][x]:
                y += 1
            self.grid[y][x] = color

        # 落下後の再判定は担当1に任せ、最初の消去前の座標を残す。
        self.last_clear_groups = self.find_clear_groups()
        self.last_cleared = self.clear_groups(self.last_clear_groups)
        puyo_ext.on_lock(self)
        return 0  # 共通フックの lines はテトリスの消去行数。

    def _connected_group(self, x: int, y: int) -> set[Point]:
        """指定位置から上下左右に同色のマスをたどり、座標を返す。"""
        color = self.grid[y][x]
        group = {(x, y)}
        stack = [(x, y)]
        while stack:
            cx, cy = stack.pop()
            for nx, ny in ((cx - 1, cy), (cx + 1, cy),
                           (cx, cy - 1), (cx, cy + 1)):
                if not (0 <= nx < self.cols and 0 <= ny < self.rows):
                    continue
                if (nx, ny) not in group and self.grid[ny][nx] == color:
                    group.add((nx, ny))
                    stack.append((nx, ny))
        return group

    def find_clear_groups(self) -> list[set[Point]]:
        """盤面を変えずに、同色が4個以上つながった全グループを返す。"""
        visited: set[Point] = set()
        groups = []
        for y, row in enumerate(self.grid):
            for x, color in enumerate(row):
                if not 1 <= color <= 4 or (x, y) in visited:
                    continue
                group = self._connected_group(x, y)
                visited.update(group)
                if len(group) >= 4:
                    groups.append(group)
        return groups

    def clear_groups(self, groups: list[set[Point]]) -> int:
        """検出した全グループを同時に消し、各列を下へ詰めて個数を返す。"""
        if not groups:
            return 0
        for group in groups:
            for x, y in group:
                self.grid[y][x] = 0

        # 全グループを消してから、各列の上下関係を保って詰める。
        for x in range(self.cols):
            colors = [row[x] for row in self.grid if row[x]]
            column = [0] * (self.rows - len(colors)) + colors
            for y, color in enumerate(column):
                self.grid[y][x] = color
        return sum(len(group) for group in groups)

    def _draw_cell(self, screen: pg.Surface, rect: pg.Rect,
                   color: int) -> None:
        """丸いぷよと左上のハイライトを描く。"""
        x, y = rect.center
        radius = rect.width // 2 - 1
        pg.draw.circle(screen, cfg.PUYO_COLORS[color], (x, y), radius)
        pg.draw.circle(screen, cfg.WHITE, (x - 7, y - 8), 5)
