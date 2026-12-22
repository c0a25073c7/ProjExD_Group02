"""7種類のテトリミノを積み、埋まった行を消す盤面。"""

import random

import pygame as pg

import settings as cfg
from core.board_base import BoardBase
from features import tetris_assist

# I は4×4の左上を基準に、北・東・南・西の順で各姿勢を持つ。
I_STATES = (
    ((0, 1), (1, 1), (2, 1), (3, 1)),
    ((2, 0), (2, 1), (2, 2), (2, 3)),
    ((0, 2), (1, 2), (2, 2), (3, 2)),
    ((1, 0), (1, 1), (1, 2), (1, 3)),
)

# 色番号 1〜7 に対応する初期姿勢。J・L・S・T・Z は中心が (0, 0)。
SHAPES = (
    I_STATES[0],                          # I
    ((-1, -1), (-1, 0), (0, 0), (1, 0)),  # J
    ((1, -1), (-1, 0), (0, 0), (1, 0)),   # L
    ((1, 0), (2, 0), (1, 1), (2, 1)),     # O
    ((0, -1), (1, -1), (-1, 0), (0, 0)),  # S
    ((0, -1), (-1, 0), (0, 0), (1, 0)),   # T
    ((-1, -1), (0, -1), (0, 0), (1, 0)),  # Z
)

# (回転前, 回転後) ごとの移動候補。右が +x、下が +y で先頭から試す。
JLSTZ_KICKS = {
    (0, 1): ((0, 0), (-1, 0), (-1, -1), (0, 2), (-1, 2)),
    (1, 0): ((0, 0), (1, 0), (1, 1), (0, -2), (1, -2)),
    (1, 2): ((0, 0), (1, 0), (1, 1), (0, -2), (1, -2)),
    (2, 1): ((0, 0), (-1, 0), (-1, -1), (0, 2), (-1, 2)),
    (2, 3): ((0, 0), (1, 0), (1, -1), (0, 2), (1, 2)),
    (3, 2): ((0, 0), (-1, 0), (-1, 1), (0, -2), (-1, -2)),
    (3, 0): ((0, 0), (-1, 0), (-1, 1), (0, -2), (-1, -2)),
    (0, 3): ((0, 0), (1, 0), (1, -1), (0, 2), (1, 2)),
}

I_KICKS = {
    (0, 1): ((0, 0), (-2, 0), (1, 0), (-2, 1), (1, -2)),
    (1, 0): ((0, 0), (2, 0), (-1, 0), (2, -1), (-1, 2)),
    (1, 2): ((0, 0), (-1, 0), (2, 0), (-1, -2), (2, 1)),
    (2, 1): ((0, 0), (1, 0), (-2, 0), (1, 2), (-2, -1)),
    (2, 3): ((0, 0), (2, 0), (-1, 0), (2, -1), (-1, 2)),
    (3, 2): ((0, 0), (-2, 0), (1, 0), (-2, 1), (1, -2)),
    (3, 0): ((0, 0), (1, 0), (-2, 0), (1, 2), (-2, -1)),
    (0, 3): ((0, 0), (-1, 0), (2, 0), (-1, -2), (2, 1)),
}


class TetrisBoard(BoardBase):
    """テトリミノの生成、SRS回転、ハードドロップ、行消去を担当する。"""

    def __init__(self) -> None:
        """10列20行の盤面を用意する。"""
        super().__init__(*cfg.TETRIS_GRID)

    def _make_piece(self) -> None:
        """毎回独立に7種類から1つ選び、北向きで出現させる。"""
        self.kind = random.randint(1, len(SHAPES))
        self.rotation = 0
        shape = SHAPES[self.kind - 1]
        if self.kind in (1, 4):
            # I と O は4列幅の左上を基準にして、出現するマスを中央に保つ。
            self.x, self.y = self.cols // 2 - 2, 0
        self.piece = [(x, y, self.kind) for x, y in shape]
        tetris_assist.on_spawn(self)

    def rotate(self, clockwise: bool) -> bool:
        """SRSの候補を順に試し、配置可能な最初の位置で回転を確定する。"""
        if self.kind == 4:
            return False

        target = (self.rotation + (1 if clockwise else -1)) % 4
        if self.kind == 1:
            rotated = [(x, y, self.kind) for x, y in I_STATES[target]]
            kicks = I_KICKS
        else:
            if clockwise:
                rotated = [(-y, x, c) for x, y, c in self.piece]
            else:
                rotated = [(y, -x, c) for x, y, c in self.piece]
            kicks = JLSTZ_KICKS

        for dx, dy in kicks[self.rotation, target]:
            if self.fits(rotated, dx, dy):
                self.piece = rotated
                self.rotation = target
                self.x += dx
                self.y += dy
                self._ground_ms = 0  # 回転成功時だけ接地猶予を取り直す。
                return True
        return False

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
