"""Tile Bloom - Group 02 の共通基本機能。"""
import os
import random

import pygame as pg

os.chdir(os.path.dirname(os.path.abspath(__file__)))

COLS, ROWS = 9, 15
CELL = 36
Point = tuple[int, int]
# 回転の中心を (0, 0) とした相対座標。色番号は 1 から始まる。
SHAPES = (
    ((0, 0), (1, 0)),
    ((-1, 0), (0, 0), (1, 0)),
    ((0, 0), (1, 0), (0, 1)),
    ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1)),
    ((0, 0), (-1, 0), (1, 0), (-1, -1), (1, -1)),
)
COLORS = ("#202E43", "#69E3C2", "#FFB86B", "#A99BFF", "#FF8098", "#71C6FF")
MINT = "#69E3C2"
WHITE = "#F3F6FF"


class Game:
    """盤面、操作中のピース、落下時間を管理する。"""

    def __init__(self) -> None:
        self.board = [[0] * COLS for _ in range(ROWS)]
        self.over = False
        self.cleared: list[int] = []
        self.interval = 620
        self.spawn()

    def spawn(self) -> None:
        """新しいピースを上端に置き、置けなければ終了する。"""
        self.kind = random.randint(1, len(SHAPES))
        self.shape = SHAPES[self.kind - 1]
        self.x = COLS // 2
        self.y = -min(y for _, y in self.shape)
        self.elapsed = 0
        self.over = not self.fits(self.cells())

    def cells(self, dx: int = 0, dy: int = 0) -> list[Point]:
        """移動先の全マスを盤面座標で返す。"""
        return [(self.x + x + dx, self.y + y + dy) for x, y in self.shape]

    def fits(self, cells: list[Point]) -> bool:
        """全マスが盤内で固定済みのタイルに重ならないか調べる。"""
        return all(0 <= x < COLS and 0 <= y < ROWS and not self.board[y][x]
                   for x, y in cells)

    def move(self, dx: int, dy: int) -> bool:
        """移動できた場合だけ座標を更新する。"""
        if not self.fits(self.cells(dx, dy)):
            return False
        self.x += dx
        self.y += dy
        return True

    def rotate(self) -> None:
        """右回転し、壁や天井に当たるときは中心を少しずらす。"""
        before = self.shape
        self.shape = tuple((-y, x) for x, y in before)
        for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            if self.move(dx, dy):
                return
        self.shape = before

    def clear(self) -> list[int]:
        """横一列と3×3を同時消去し、連鎖ごとの消去マス数を返す。"""
        counts = []
        while True:
            targets = {(x, y) for y, row in enumerate(self.board)
                       if all(row) for x in range(COLS)}
            for y in range(ROWS - 2):
                for x in range(COLS - 2):
                    if all(all(row[x:x + 3]) for row in self.board[y:y + 3]):
                        targets.update((x + i, y + j) for i in range(3)
                                       for j in range(3))
            if not targets:
                return counts
            counts.append(len(targets))
            for x, y in targets:
                self.board[y][x] = 0
            # 消去後は各列を下に詰め、再度そろった場所を調べる。
            for x in range(COLS):
                tiles = [row[x] for row in self.board if row[x]]
                column = [0] * (ROWS - len(tiles)) + tiles
                for y, value in enumerate(column):
                    self.board[y][x] = value

    def lock(self) -> None:
        """着地したピースを固定し、消去処理後に次を出す。"""
        for x, y in self.cells():
            self.board[y][x] = self.kind
        self.cleared = self.clear()
        self.spawn()

    def update(self, ms: int, fast: bool) -> None:
        """経過ミリ秒に応じて自動落下させる。"""
        self.elapsed += ms
        if self.elapsed >= (45 if fast else self.interval):
            self.elapsed = 0
            if not self.move(0, 1):
                self.lock()

    def handle(self, key: int) -> None:
        """キー入力を処理する。"""
        if self.over:
            if key == pg.K_r:
                self.__init__()
        elif key in (pg.K_LEFT, pg.K_RIGHT):
            self.move(1 if key == pg.K_RIGHT else -1, 0)
        elif key == pg.K_UP:
            self.rotate()
        elif key == pg.K_SPACE:
            while self.move(0, 1):
                pass
            self.lock()


def draw(screen: pg.Surface, game: Game, fonts: list[pg.font.Font]) -> None:
    """盤面、消去条件、操作方法を描画する。"""
    screen.fill("#0E1727")

    def label(s: str, x: int, y: int, size: int = 0, color: str = WHITE) -> None:
        screen.blit(fonts[size].render(s, True, color), (x, y))

    def tile(x: int, y: int, kind: int) -> None:
        rect = pg.Rect(30 + x * CELL, 32 + y * CELL, CELL - 3, CELL - 3)
        pg.draw.rect(screen, COLORS[kind], rect, border_radius=7)
        if kind:
            pg.draw.line(screen, WHITE, (rect.x + 7, rect.y + 5),
                         (rect.right - 7, rect.y + 5), 2)

    for y, row in enumerate(game.board):
        for x, kind in enumerate(row):
            tile(x, y, kind)
    if not game.over:
        for x, y in game.cells():
            tile(x, y, game.kind)
    label("GROUP  02    /    PUZZLE", 390, 38, 0, MINT)
    label("Tile Bloom", 388, 70, 2)
    label("CLEAR PATTERNS", 390, 161, 0, MINT)
    for i in range(9):
        pg.draw.rect(screen, COLORS[3], (390 + 16 * i, 196, 13, 13), border_radius=3)
        pg.draw.rect(screen, MINT, (390 + 16 * (i % 3), 234 + 16 * (i // 3),
                                    13, 13), border_radius=3)
    label("3 x 3", 455, 246, 1)
    label("Any colors count", 390, 296)
    label("CONTROLS", 390, 368, 0, MINT)
    for i, line in enumerate(("Left / Right    Move", "Up                 Rotate",
                              "Down            Fall faster", "Space            Drop",
                              "Esc                Quit")):
        label(line, 390, 403 + i * 32)
    if game.over:
        pg.draw.rect(screen, "#101828", (39, 236, 304, 118), border_radius=14)
        label("GAME OVER", 106, 257, 1)
        label("Press R to restart", 118, 304, 0, MINT)


def main() -> None:
    """60 FPSを上限に入力、更新、描画を繰り返す。"""
    pg.init()
    screen = pg.display.set_mode((640, 600))
    pg.display.set_caption("Tile Bloom | Group 02")
    fonts = [pg.font.Font(None, n) for n in (24, 36, 54)]
    clock = pg.time.Clock()
    game = Game()
    running = True
    while running:
        ms = clock.tick(60)
        for event in pg.event.get():
            if event.type == pg.QUIT:
                running = False
            elif event.type == pg.KEYDOWN:
                if event.key == pg.K_ESCAPE:
                    running = False
                else:
                    game.handle(event.key)
        if not game.over:
            game.update(ms, pg.key.get_pressed()[pg.K_DOWN])
        draw(screen, game, fonts)
        pg.display.flip()
    pg.quit()


if __name__ == "__main__":
    main()
