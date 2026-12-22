"""7種類のテトリミノを積み、埋まった行を消す盤面。"""

import random

import pygame as pg

import settings as cfg
from core.board_base import BoardBase
from features import tetris_assist

# 色番号 1〜7 に対応する初期姿勢。I と O はマスの境界が回転中心。
SHAPES = (
    ((-1, 0), (0, 0), (1, 0), (2, 0)),    # I
    ((-1, -1), (-1, 0), (0, 0), (1, 0)),  # J
    ((1, -1), (-1, 0), (0, 0), (1, 0)),   # L
    ((0, 0), (1, 0), (0, 1), (1, 1)),     # O
    ((0, -1), (1, -1), (-1, 0), (0, 0)),  # S
    ((0, -1), (-1, 0), (0, 0), (1, 0)),   # T
    ((-1, -1), (0, -1), (0, 0), (1, 0)),  # Z
)


class TetrisBoard(BoardBase):
    """テトリミノの生成、ハードドロップ、行消去を担当する。"""

    def __init__(self) -> None:
        """10列20行の盤面を用意する。"""
        super().__init__(*cfg.TETRIS_GRID)

    def _make_piece(self) -> None:
        """毎回独立に7種類から1つ選ぶ。"""
        self.kind = random.randint(1, len(SHAPES))
        shape = SHAPES[self.kind - 1]
        if self.kind == 4:  # O の基準点は左上のマス。
            self.y = 0
        self.half_pivot = self.kind in (1, 4)
        self.piece = [(x, y, self.kind) for x, y in shape]
        tetris_assist.on_spawn(self)

    def handle_keydown(self, key: int) -> None:
        """Space のときは着地位置で直ちに固定する。"""
        if not self.over and key == cfg.KEYS["drop"]:
            while self.move(0, 1):
                pass
            self.lock()
        else:
            super().handle_keydown(key)

    def _fix(self) -> int:
        """4マスを固定し、埋まった行をまとめて取り除いた行数を返す。"""
        for ox, oy, color in self.piece:
            self.grid[self.y + oy][self.x + ox] = color
        remaining = [row for row in self.grid if not all(row)]
        lines = self.rows - len(remaining)
        self.grid = [[0] * self.cols for _ in range(lines)] + remaining
        return lines

    def _draw_cell(self, screen: pg.Surface, rect: pg.Rect,
                   color: int) -> None:
        """上辺に光を入れた角丸ブロックを描く。"""
        pg.draw.rect(screen, cfg.TETRIS_COLORS[color], rect, border_radius=4)
        pg.draw.line(screen, cfg.WHITE, (rect.left + 4, rect.top + 3),
                     (rect.right - 5, rect.top + 3), 2)
