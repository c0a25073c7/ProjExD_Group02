"""両盤面で共通の入力、落下、衝突判定、固定、描画を扱う。"""

from abc import ABC, abstractmethod

import pygame as pg

import settings as cfg
from features import chara_skill, level_garbage, score_ranking

Cell = tuple[int, int, int]  # 基準点からの相対 x, 相対 y, 色番号


class BoardBase(ABC):
    """固定済みの二次元配列と操作中のピースを分けて管理する。"""

    def __init__(self, origin: tuple[int, int], cols: int, rows: int,
                 cell_size: int) -> None:
        """盤面の寸法と画面内の位置を設定して開始する。"""
        self.cols = cols
        self.rows = rows
        self.cell_size = cell_size
        self.rect = pg.Rect(origin, (cols * cell_size, rows * cell_size))
        self.piece: list[Cell] = []
        self.half_pivot = False
        self.reset()

    def reset(self) -> None:
        """盤面と入力状態を初期化し、最初のピースを出す。"""
        self.grid = [[0] * self.cols for _ in range(self.rows)]
        level_garbage.reset(self)  # 追加
        self.release_keys()
        self.spawn()

    def spawn(self) -> None:
        """上端に次のピースを出し、配置できない場合は終了する。"""
        self.x, self.y = self.cols // 2 - 1, 1
        self._fall_ms = self._ground_ms = 0
        self._make_piece()
        self.over = not self.fits(self.piece)

    @abstractmethod
    def _make_piece(self) -> None:
        """盤面のルールに応じて self.piece に新しい形と色を設定する。"""

    def fits(self, piece: list[Cell], dx: int = 0, dy: int = 0) -> bool:
        """指定した相対移動後に全マスが盤内の空きに収まるか調べる。"""
        for ox, oy, _ in piece:
            x, y = self.x + dx + ox, self.y + dy + oy
            if not (0 <= x < self.cols and 0 <= y < self.rows):
                return False
            if self.grid[y][x]:
                return False
        return True

    def move(self, dx: int, dy: int) -> bool:
        """移動できるときだけ基準点を更新し、成否を返す。"""
        if not self.fits(self.piece, dx, dy):
            return False
        self.x += dx
        self.y += dy
        return True

    def rotate(self, clockwise: bool) -> bool:
        """基準点を動かさずに90度回し、衝突時は元の形を保つ。"""
        # I と O は (0.5, 0.5)、それ以外は (0, 0) を中心に回す。
        offset = 1 if self.half_pivot else 0
        if clockwise:
            rotated = [(offset - y, x, c) for x, y, c in self.piece]
        else:
            rotated = [(y, offset - x, c) for x, y, c in self.piece]
        if not self.fits(rotated):
            return False
        self.piece = rotated
        return True

    def release_keys(self) -> None:
        """盤面切替やフォーカス喪失時に長押しを解除する。"""
        self._directions: list[int] = []
        self._repeat_ms = 0
        self._soft_drop = False

    def handle_keydown(self, key: int) -> None:
        """左右と下は押した瞬間にも1マス動かし、回転は単発で扱う。"""
        keys = cfg.KEYS
        if self.over:
            if key == keys["retry"]:
                self.reset()
            return
        if key in (keys["left"], keys["right"]):
            if key not in self._directions:
                self._directions.append(key)
                self._repeat_ms = cfg.REPEAT_DELAY_MS
                self._step_sideways()
        elif key == keys["down"] and not self._soft_drop:
            self._soft_drop = True
            self._fall_ms = 0
            self.move(0, 1)
        elif key in keys["cw"] or key == keys["ccw"]:
            self.rotate(key in keys["cw"])

    def handle_keyup(self, key: int) -> None:
        """離されたキーを長押し対象から外す。"""
        if key in self._directions:
            self._directions.remove(key)
        elif key == cfg.KEYS["down"]:
            self._soft_drop = False
            self._fall_ms = 0

    def _step_sideways(self) -> None:
        """左右同時押しでは後から押した方向へ進む。"""
        self.move(-1 if self._directions[-1] == cfg.KEYS["left"] else 1, 0)

    def update(self, ms: int) -> None:
        """経過ミリ秒に応じてリピート、落下、接地中の固定を進める。"""
        if self.over:
            return
        if self._directions:
            self._repeat_ms -= ms
            while self._repeat_ms <= 0:
                self._step_sideways()
                self._repeat_ms += cfg.REPEAT_INTERVAL_MS

        if not self.fits(self.piece, dy=1):
            self._ground_ms += ms
            if self._ground_ms >= cfg.LOCK_DELAY_MS:
                self.lock()
            return

        self._ground_ms = 0
        self._fall_ms += ms

        # 担当4：経過時間に応じて自然落下速度を変更する
        interval = (
            cfg.SOFT_DROP_MS if self._soft_drop
            else level_garbage.get_fall_ms(self)
        )
        while self._fall_ms >= interval:
            self._fall_ms -= interval
            if not self.move(0, 1):
                self._fall_ms = 0
                break

    @abstractmethod
    def _fix(self) -> int:
        """ピースを固定し、消した行数を返す。"""

    def lock(self) -> None:
        """固定処理後、次のピースを出す前に各担当へ一度ずつ通知する。"""
        lines = self._fix()
        score_ranking.on_lock(self, lines)
        level_garbage.on_lock(self, lines)
        chara_skill.on_lock(self, lines)
        self.spawn()

    def _cell_rect(self, x: int, y: int) -> pg.Rect:
        """盤面座標をグリッド線の幅を除いた描画領域に変換する。"""
        size = self.cell_size
        return pg.Rect(self.rect.x + x * size, self.rect.y + y * size,
                       size - 1, size - 1)

    def draw(self, screen: pg.Surface) -> None:
        """固定済みのマスと操作中のピースを重ねて描く。"""
        pg.draw.rect(screen, cfg.GRID, self.rect)
        for y, row in enumerate(self.grid):
            for x, color in enumerate(row):
                rect = self._cell_rect(x, y)
                pg.draw.rect(screen, cfg.WELL, rect)
                if color:
                    self._draw_cell(screen, rect, color)
        if not self.over:
            for ox, oy, color in self.piece:
                rect = self._cell_rect(self.x + ox, self.y + oy)
                self._draw_cell(screen, rect, color)

    @abstractmethod
    def _draw_cell(self, screen: pg.Surface, rect: pg.Rect,
                   color: int) -> None:
        """盤面の種類に合わせて指定色の1マスを描く。"""
