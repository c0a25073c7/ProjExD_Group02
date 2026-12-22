"""担当5の拡張機能（シンプル版：ゲージ満タンでFキーを押すと下2段消去）。"""

import pygame as pg

SKILL_MAX = 100
GAIN_PER_LINE = 25   # 1ライン消すたびに+25（4ラインで満タン）
CLEAR_ROWS = 2       # スキルで消す行数
SKILL_KEY = pg.K_f   # 発動キー（Fキー）

_gauge = 0
_tetris_board = None
_orig_flip = pg.display.flip
_font = None


def _use_skill() -> None:
    """下から2段消して、上から空の行を足す。"""
    global _gauge
    if _tetris_board is None or _gauge < SKILL_MAX:
        return

    grid = _tetris_board.grid
    cols = _tetris_board.cols
    for _ in range(CLEAR_ROWS):
        if grid:
            grid.pop()
            grid.insert(0, [0] * cols)

    _gauge = 0
    print("スキル発動！下から2段消去しました")


def _draw_gauge() -> None:
    """テトリス盤面の下にゲージだけシンプルに描く。"""
    global _font
    screen = pg.display.get_surface()
    if screen is None or _tetris_board is None:
        return

    if _font is None:
        _font = pg.font.Font(None, 24)

    rect = _tetris_board.rect
    x, y, w, h = rect.x, rect.bottom + 14, rect.w, 14

    # ゲージの枠と中身
    pg.draw.rect(screen, "#1E293B", (x, y, w, h), border_radius=6)
    fill_w = int(w * (_gauge / SKILL_MAX))
    color = "#FFD166" if _gauge >= SKILL_MAX else "#69E3C2"
    if fill_w > 0:
        pg.draw.rect(screen, color, (x, y, fill_w, h), border_radius=6)

    # 文字（満タンのときだけ押し方を表示）
    if _gauge >= SKILL_MAX:
        text = "READY! Press [F] to clear 2 rows"
        text_color = "#FFD166"
    else:
        text = f"SKILL: {_gauge}/{SKILL_MAX}"
        text_color = "#F3F6FF"

    img = _font.render(text, True, text_color)
    screen.blit(img, img.get_rect(center=(rect.centerx, y + 26)))


def _hooked_flip() -> None:
    """描画更新の直前にキー入力チェックとゲージ描画を行う。"""
    # Fキーが押されていて満タンならスキル発動
    if pg.get_init() and _gauge >= SKILL_MAX:
        if pg.key.get_pressed()[SKILL_KEY]:
            _use_skill()

    _draw_gauge()
    _orig_flip()


def on_lock(board, lines: int) -> None:
    """テトリスのブロックが固定されたときに呼ばれる。"""
    global _gauge, _tetris_board
    if board.__class__.__name__ != "TetrisBoard":
        return

    _tetris_board = board
    if lines > 0:
        _gauge = min(SKILL_MAX, _gauge + lines * GAIN_PER_LINE)


# このファイルが読み込まれた時点でゲージ描画を有効にする
pg.display.flip = _hooked_flip