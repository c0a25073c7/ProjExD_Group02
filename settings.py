"""画面、素材、キー割り当て、操作時間の共通設定。"""

import pygame as pg

SCREEN_SIZE = (1280, 720)
FPS = 60

# 各盤面の左上の画面座標、列数、行数、1マスのピクセル数。
TETRIS_GRID = ((340, 82), 10, 20, 27)
PUYO_GRID = ((670, 82), 6, 12, 45)
ASSETS = {
    "background": "fig/pg_bg.jpg",
    "left": "fig/2.png",
    "right": "fig/0.png",
}
FONT_NAMES = (
    "meiryo", "yugothic", "msgothic", "hiraginosans", "notosanscjkjp",
    "ipagothic",
)

NAVY = "#152742"
GRID = "#243955"
WELL = "#102039"
WHITE = "#F8FCFF"
SKY = "#C4E9FF"
GRASS = "#B8DC70"
MINT = "#58F4D1"
GOLD = "#FFD464"
# 盤面の値をそのまま添字にする。0 は空きマス。
TETRIS_COLORS = (
    WELL, "#42D9FA", "#528BFF", "#FF9F42", "#FFDB50",
    "#5AD984", "#B687FF", "#FF607C",
)
PUYO_COLORS = (WELL, "#FF5676", "#57A5FF", "#5DDD88", "#FFD449")

KEYS = {
    "left": pg.K_LEFT,
    "right": pg.K_RIGHT,
    "down": pg.K_DOWN,
    "cw": (pg.K_x, pg.K_UP),
    "ccw": pg.K_z,
    "drop": pg.K_SPACE,
    "switch": pg.K_TAB,
    "retry": pg.K_r,
    "quit": pg.K_ESCAPE,
}
REPEAT_DELAY_MS = 170
REPEAT_INTERVAL_MS = 50
FALL_MS = 700
SOFT_DROP_MS = 40
LOCK_DELAY_MS = 400
