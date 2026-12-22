"""担当6の拡張機能（NEXTピースプレビュー描画）。"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pygame as pg

import settings as cfg

if TYPE_CHECKING:
    from core.board_base import BoardBase


def _extract_preview_cells(board: "BoardBase") -> list[tuple[int, int, Any]]:
    """盤面から次のピース/ぷよの相対座標と色を取り出す。"""
    for attr in ("next_shape", "next_cells", "next_blocks"):
        val = getattr(board, attr, None)
        if isinstance(val, (list, tuple)) and val:
            cells: list[tuple[int, int, Any]] = []
            for item in val:
                if isinstance(item, (list, tuple)) and len(item) >= 2:
                    color = item[2] if len(item) >= 3 else cfg.MINT
                    cells.append((int(item[0]), int(item[1]), color))
            if cells:
                return cells

    next_piece = getattr(board, "next_piece", None)
    if next_piece is not None:
        shape = getattr(next_piece, "shape", None)
        if shape is None and isinstance(next_piece, dict):
            shape = next_piece.get("shape")
        color = getattr(next_piece, "color", None)
        if color is None and isinstance(next_piece, dict):
            color = next_piece.get("color", cfg.MINT)
        if isinstance(shape, (list, tuple)) and shape:
            cells = []
            for r, row in enumerate(shape):
                if isinstance(row, (list, tuple)):
                    for c, v in enumerate(row):
                        if v:
                            cells.append((c, r, color or cfg.MINT))
            if cells:
                return cells

    for attr in ("next_pair", "next_puyo", "next_colors"):
        val = getattr(board, attr, None)
        if isinstance(val, (list, tuple)) and val:
            return [(0, idx, color) for idx, color in enumerate(val[:2])]

    return [(0, 0, cfg.GOLD), (0, 1, cfg.MINT)]


def _resolve_color(color: Any, fallback: Any) -> Any:
    """有効な色指定なら返し、そうでなければフォールバック色を返す。"""
    if isinstance(color, tuple) and len(color) in (3, 4):
        return color
    if isinstance(color, str):
        return color
    return fallback


def draw_next_preview(screen: pg.Surface, board: "BoardBase") -> None:
    """TETRIS枠の上辺に揃え、右端がTETRIS枠の左辺にくっつく位置にNEXTを描画する。"""
    rect = getattr(board, "rect", pg.Rect(440, 90, 400, 520))
    # main.py の draw_board() と同じ外枠基準
    frame = pg.Rect(rect.x - 12, rect.y - 60, rect.w + 24, rect.h + 72)

    box_w, box_h = 116, 116
    if rect.centerx < cfg.SCREEN_SIZE[0] // 2:
        # TETRIS側：右端を TETRIS 外枠の左辺に密着させる
        x = frame.left - box_w
    else:
        # PUYO側：左端を PUYO 外枠の右辺に密着させる（画面外に出ないよう制限）
        x = min(frame.right, cfg.SCREEN_SIZE[0] - box_w - 8)
    y = frame.top
    box_rect = pg.Rect(x, y, box_w, box_h)

    pg.draw.rect(screen, cfg.NAVY, box_rect, border_radius=14)
    pg.draw.rect(screen, cfg.MINT, box_rect, width=3, border_radius=14)

    font = pg.font.Font(None, 26)
    title_surf = font.render("NEXT", True, cfg.WHITE)
    screen.blit(title_surf, title_surf.get_rect(midtop=(box_rect.centerx, box_rect.y + 10)))

    cells = _extract_preview_cells(board)
    min_x, max_x = min(c[0] for c in cells), max(c[0] for c in cells)
    min_y, max_y = min(c[1] for c in cells), max(c[1] for c in cells)
    span_w, span_h = max(1, max_x - min_x + 1), max(1, max_y - min_y + 1)
    cell_size = max(12, min(24, (box_rect.w - 32) // span_w, (box_rect.h - 52) // span_h))

    origin_x = box_rect.centerx - (span_w * cell_size) // 2
    origin_y = box_rect.y + 42 + (box_rect.h - 52 - span_h * cell_size) // 2

    for dx, dy, raw_color in cells:
        p_rect = pg.Rect(
            origin_x + (dx - min_x) * cell_size,
            origin_y + (dy - min_y) * cell_size,
            cell_size - 2,
            cell_size - 2,
        )
        color = _resolve_color(raw_color, cfg.MINT)
        pg.draw.rect(screen, color, p_rect, border_radius=4)
        pg.draw.rect(screen, cfg.WHITE, p_rect, width=1, border_radius=4)


def on_draw(screen: pg.Surface, board: "BoardBase") -> None:
    """基本描画後の画面と操作中の盤面を受け取り、NEXTプレビューを描画する。"""
    draw_next_preview(screen, board)