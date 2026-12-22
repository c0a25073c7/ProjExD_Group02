"""スコア計算と表示を行うシンプルなモジュール。"""

from typing import Any

import pygame as pg

import settings as cfg

# スコア計算用定数
TETRIS_LINE_SCORES: dict[int, int] = {1: 100, 2: 300, 3: 500, 4: 800}
PUYO_BASE_SCORE: int = 100
CHAIN_MULTIPLIER_STEP: float = 0.5


class ScoreManager:
    """テトリスとぷよぷよ両方のスコアを管理する。"""

    def __init__(self) -> None:
        """各盤面のスコアを 0 で初期化する。"""
        self.scores: dict[str, int] = {"tetris": 0, "puyo": 0}

    def reset_board(self, mode: str) -> None:
        """指定した盤面（'tetris' または 'puyo'）のスコアを 0 に戻す。"""
        self.scores[mode] = 0

    def add_score(self, mode: str, cleared_value: Any) -> int:
        """消去結果から得点を計算し、対象盤面のスコアに加算する。"""
        gained = 0
        if isinstance(cleared_value, list):
            for chain_idx, count in enumerate(cleared_value):
                multiplier = 1.0 + chain_idx * CHAIN_MULTIPLIER_STEP
                gained += int(count * PUYO_BASE_SCORE * multiplier)
        elif isinstance(cleared_value, int) and cleared_value > 0:
            if mode == "tetris":
                gained = TETRIS_LINE_SCORES.get(cleared_value, cleared_value * 200)
            else:
                gained = cleared_value * PUYO_BASE_SCORE

        self.scores[mode] += gained
        return gained

    def draw_panel(self, screen: pg.Surface, labels: Any, mode: str,
                   center_x: int, top_y: int) -> None:
        """指定した座標に現在のスコアを描画する。"""
        panel = pg.Rect(center_x - 87, top_y, 174, 72)
        pg.draw.rect(screen, cfg.NAVY, panel, border_radius=14)
        labels.draw(screen, (center_x, top_y + 18), "SCORE", color=cfg.MINT)
        labels.draw(screen, (center_x, top_y + 46),
                    f"{self.scores[mode]:,}", color=cfg.WHITE, large=True)


# main.py と core/board_base.py の両方から共有して使うインスタンス
score_manager = ScoreManager()


def on_lock(board: Any, cleared_value: Any) -> None:
    """ピース固定時に board_base.py から呼ばれるスコア加算処理。"""
    mode = "tetris" if board.__class__.__name__ == "TetrisBoard" else "puyo"
    score_manager.add_score(mode, cleared_value)