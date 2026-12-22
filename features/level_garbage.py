"""担当4の拡張機能。時間経過による落下速度の上昇。"""

from typing import TYPE_CHECKING

import pygame as pg

import settings as cfg

if TYPE_CHECKING:
    from core.board_base import BoardBase


LEVEL_INTERVAL_MS = 5000  # レベル上昇間隔
SPEED_INCREMENT = 0.2     # 速度上昇量
MAX_SPEED = 3.0           # 最大速度倍率


def reset(board: "BoardBase") -> None:
    """開始時間を初期化する。"""
    board.level_start_ms = pg.time.get_ticks()


def get_elapsed_ms(board: "BoardBase") -> int:
    """ゲーム開始からの経過時間を取得する。"""
    return pg.time.get_ticks() - board.level_start_ms


def get_level(board: "BoardBase") -> int:
    """経過時間に応じたレベルを返す。"""
    return min(get_elapsed_ms(board) // LEVEL_INTERVAL_MS + 1, 11)


def get_speed(board: "BoardBase") -> float:
    """現在の落下速度倍率を返す。"""
    return min(
        1.0 + (get_level(board) - 1) * SPEED_INCREMENT,
        MAX_SPEED
    )


def get_fall_ms(board: "BoardBase") -> int:
    """速度倍率に応じた自然落下間隔を返す。"""
    return int(cfg.FALL_MS / get_speed(board))


def on_lock(board: "BoardBase", lines: int) -> None:
    """固定後の盤面と消去行数を受け取る。"""
    pass


def on_draw(screen: pg.Surface, board: "BoardBase") -> None:
    """レベル、経過時間、速度倍率を画面上部に表示する。"""
    level = get_level(board)
    speed = get_speed(board)

    elapsed_seconds = get_elapsed_ms(board) // 1000
    minutes = elapsed_seconds // 60
    seconds = elapsed_seconds % 60

    text = (
        f"LEVEL {level}    "
        f"TIME {minutes:02d}:{seconds:02d}    "
        f"SPEED x{speed:.1f}"
    )

    font = pg.font.Font(None, 28)
    image = font.render(text, True, cfg.WHITE)

    panel = pg.Rect(400, 5, 480, 30)

    pg.draw.rect(
        screen,
        cfg.NAVY,
        panel,
        border_radius=10
    )

    screen.blit(
        image,
        image.get_rect(center=panel.center)
    )