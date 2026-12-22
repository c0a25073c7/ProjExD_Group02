"""4色の組ぷよを分離落下させて積む盤面。"""

import random
from operator import itemgetter

import pygame as pg

import settings as cfg
from core.board_base import BoardBase
from features import puyo_ext


class PuyoBoard(BoardBase):
    """軸ぷよと子ぷよを操作し、接地後は各列に固定する。"""

    def __init__(self) -> None:
        """6列12行の盤面を用意する。"""
        super().__init__(*cfg.PUYO_GRID)

    def _make_piece(self) -> None:
        """軸とその上の子の色をそれぞれ独立に選ぶ。"""
        self.piece = [(0, 0, random.randint(1, 4)),
                      (0, -1, random.randint(1, 4))]

    def _fix(self) -> int:
        """下側から順に各列の空きまで落とし、消去せずに固定する。"""
        ordered = sorted(self.piece, key=itemgetter(1), reverse=True)
        for ox, oy, color in ordered:
            x, y = self.x + ox, self.y + oy
            while y + 1 < self.rows and not self.grid[y + 1][x]:
                y += 1
            self.grid[y][x] = color
        puyo_ext.on_lock(self)
        return 0

    def _draw_cell(self, screen: pg.Surface, rect: pg.Rect,
                   color: int) -> None:
        """丸いぷよと左上のハイライトを描く。"""
        x, y = rect.center
        radius = rect.width // 2 - 1
        pg.draw.circle(screen, cfg.PUYO_COLORS[color], (x, y), radius)
        pg.draw.circle(screen, cfg.WHITE, (x - 7, y - 8), 5)
