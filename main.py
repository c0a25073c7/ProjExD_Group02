"""グループ02の落ち物パズル。Tab で操作する盤面を切り替える。"""

import os

import pygame as pg

import settings as cfg
from core.board_base import BoardBase
from core.character import CharacterView, load_image
from core.puyo_board import PuyoBoard
from core.tetris_board import TetrisBoard
from features import ui_fx
from features.score_ranking import score_manager

os.chdir(os.path.dirname(os.path.abspath(__file__)))


class Labels:
    """日本語フォントの有無に合わせて画面内の表記を選ぶ。"""

    def __init__(self) -> None:
        """日本語書体を探し、見つからなければ標準書体と英語を使う。"""
        self.heading = pg.font.Font(None, 40)
        self.font = pg.font.Font(None, 25)
        self.japanese = False
        for name in cfg.FONT_NAMES:
            path = pg.font.match_font(name, bold=True)
            if not path:
                continue
            try:
                font = pg.font.Font(path, 17)
            except (OSError, pg.error):
                continue
            # 未収録文字すべてに同じ代替記号が返る書体も除く。
            glyphs = font.metrics("操作こうかとん")
            if all(glyphs) and len(set(glyphs)) > 1:
                self.font = font
                self.japanese = True
                break

    def draw(self, screen: pg.Surface, center: tuple[int, int], text: str,
             english: str = "", color: str = cfg.WHITE,
             large: bool = False) -> None:
        """ラベルを中央揃えで描く。大見出しには英数字を使う。"""
        font = self.heading if large else self.font
        if not text.isascii() and not self.japanese:
            text = english
        image = font.render(text, True, color)
        screen.blit(image, image.get_rect(center=center))


def make_background(labels: Labels) -> pg.Surface:
    """背景と画面下部の操作ガイドを起動時に一度だけ描く。"""
    surface = load_image("background", cfg.SCREEN_SIZE)
    if surface is None:
        surface = pg.Surface(cfg.SCREEN_SIZE)
        surface.fill(cfg.SKY)
        pg.draw.rect(surface, cfg.GRASS, (0, 408, 1280, 312))

    pg.draw.rect(surface, cfg.NAVY, (0, 650, 1280, 70))
    controls = (
        ("Tab", "Tab", "盤面切替", "Switch"),
        ("← →", "<  >", "移動", "Move"),
        ("↓", "Down", "落下", "Soft drop"),
        ("X / ↑", "X / Up", "右回転", "CW"),
        ("Z", "Z", "左回転", "CCW"),
        ("Space", "Space", "即落下 (左)", "Drop (left)"),
        ("Esc", "Esc", "終了", "Quit"),
    )
    for i, (key, alt, action, english) in enumerate(controls):
        x = 56 + i * 182
        keycap = pg.Rect(x - 34, 668, 68, 34)
        pg.draw.rect(surface, cfg.WHITE, keycap, border_radius=8)
        labels.draw(surface, (x, 685), key, alt, cfg.NAVY)
        labels.draw(surface, (x + 89, 685), action, english)
    return surface


def draw_board(screen: pg.Surface, board: BoardBase, active: bool,
               labels: Labels) -> None:
    """盤面と見出しを描き、操作中の盤面を縁取りで示す。"""
    left = isinstance(board, TetrisBoard)
    accent = cfg.MINT if left else cfg.GOLD
    rect = board.rect
    frame = pg.Rect(rect.x - 12, rect.y - 60, rect.w + 24, rect.h + 72)
    pg.draw.rect(screen, cfg.NAVY, frame, border_radius=18)
    if active:
        pg.draw.rect(screen, accent, frame, width=4, border_radius=18)
    title = "TETRIS" if left else "PUYO"
    labels.draw(screen, (rect.x + 67, rect.y - 28), title,
                color=accent, large=True)

    badge = pg.Rect(rect.right - 88, rect.y - 44, 86, 30)
    fill = accent if active else cfg.GRID
    pg.draw.rect(screen, fill, badge, border_radius=15)
    if active:
        labels.draw(screen, badge.center, "操作中", "ACTIVE", cfg.NAVY)
    else:
        labels.draw(screen, badge.center, "待機中", "IDLE")
    board.draw(screen)
    if board.over:
        bar = pg.Rect(rect.x, rect.centery - 48, rect.w, 96)
        pg.draw.rect(screen, cfg.NAVY, bar)
        labels.draw(screen, (rect.centerx, bar.y + 30),
                    "GAME OVER", large=True)
        labels.draw(screen, (rect.centerx, bar.y + 68),
                    "R で再開", "R to retry", accent)


def main() -> None:
    """60 FPS を上限に、選択した盤面だけを操作、更新する。"""
    pg.init()
    screen = pg.display.set_mode(cfg.SCREEN_SIZE)
    pg.display.set_caption("TUT Puzzle | Group 02")
    labels = Labels()
    background = make_background(labels)
    characters = (CharacterView("こうかとん", "left"),
                  CharacterView("こうかとん", "right"))
    boards = (TetrisBoard(), PuyoBoard())
    modes = ("tetris", "puyo")
    score_mgr = score_manager
    active = 0
    clock = pg.time.Clock()
    running = True
    while running:
        ms = clock.tick(cfg.FPS)
        for event in pg.event.get():
            if event.type == pg.QUIT:
                running = False
            elif event.type == pg.WINDOWFOCUSLOST:
                boards[active].release_keys()
            elif event.type == pg.KEYDOWN:
                if event.key == cfg.KEYS["quit"]:
                    running = False
                elif event.key == cfg.KEYS["switch"]:
                    boards[active].release_keys()
                    active = 1 - active
                else:
                    was_over = boards[active].over
                    boards[active].handle_keydown(event.key)
                    if was_over and not boards[active].over:
                        score_mgr.reset_board(modes[active])
            elif event.type == pg.KEYUP:
                boards[active].handle_keyup(event.key)

        if not running:
            break
        boards[active].update(ms)
        mode = modes[active]
        # 盤面側で cleared が更新されていたらスコア加算
        if getattr(boards[active], "cleared", None):
            score_mgr.add_score(mode, boards[active].cleared)
            boards[active].cleared = (
                [] if isinstance(boards[active].cleared, list) else 0
            )

        screen.blit(background, (0, 0))
        for character, x in zip(characters, (164, 1116)):
            character.draw(screen, x)
            tag = pg.Rect(x - 87, 534, 174, 42)
            pg.draw.rect(screen, cfg.NAVY, tag, border_radius=21)
            labels.draw(screen, tag.center, character.name, "Koukaton")
        # 左右にそれぞれのスコアを表示
        score_mgr.draw_panel(screen, labels, "tetris", 164, 40)
        score_mgr.draw_panel(screen, labels, "puyo", 1116, 40)
        for i, board in enumerate(boards):
            draw_board(screen, board, i == active, labels)
        ui_fx.on_draw(screen, boards[active])
        pg.display.flip()
    pg.quit()


if __name__ == "__main__":
    main()