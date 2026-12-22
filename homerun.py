"""Sunset Slugger - マウスで遊ぶ打撃チャレンジ。"""
import math
import os
import random

import pygame as pg

os.chdir(os.path.dirname(os.path.abspath(__file__)))
W, H = 960, 640
INK, CREAM, GOLD = "#192941", "#fff4cf", "#ffc455"
STAGES = [("MEADOW", 10, 3, 1.32), ("HARBOR", 12, 5, 1.10),
          ("SUMMIT", 15, 8, .96)]


class Derby:
    """投球と打球を秒単位で管理する。"""

    def __init__(self, stage: int = 0) -> None:
        self.stage = stage
        self.name, self.limit, self.goal, self.speed = STAGES[stage]
        self.used = self.hr = 0
        self.phase = "start"
        self.time = 0.
        self.swing = -2.
        self.aim = (480, 430)
        self.result = ""

    def pitch(self) -> None:
        """投球ごとに到達点と軌道を決める。"""
        self.phase, self.time, self.swing = "pitch", -.85, -2.
        self.tx = random.randint(389, 581)
        self.ty = random.randint(370, 490)
        self.bend = random.choice([0, -100, 100]) if self.stage else 0
        self.drop = random.choice([0, 80]) if self.stage == 2 else 0
        self.duration = self.speed + random.uniform(-.07, .07)

    def ball(self, t: float) -> tuple[int, int, int]:
        """遠近感をつけ、最後に変化する球を描く。"""
        u = max(0., t / self.duration)
        k = u / (1.65 - .65 * u)
        x = 493 + (self.tx - 493) * k + self.bend * math.sin(math.pi * k)
        y = 257 + (self.ty - 257) * k - 66 * math.sin(math.pi * k)
        y += self.drop * (k ** 4 - k)
        return round(x), round(y), round(6 + 15 * k)

    def click(self, pos: tuple[int, int]) -> None:
        """クリックした位置をスイングの芯とする。"""
        if self.phase == "start":
            self.pitch()
        elif self.phase == "end":
            nxt = self.stage + int(self.hr >= self.goal)
            self.__init__(nxt % len(STAGES))
            self.pitch()
        elif self.phase == "pitch" and self.swing == -2. and self.time >= 0:
            self.aim, self.swing = pos, self.time
            self.hit()

    def hit(self) -> None:
        """時間差と芯からの距離に応じて飛距離を決める。"""
        dt = self.time - self.duration
        x, y, _ = self.ball(self.time)
        dx, dy = self.aim[0] - x, self.aim[1] - y
        error = math.hypot(dx / 77, dy / 45)
        if abs(dt) > .19 or error > 1:
            self.result = ("EARLY" if dt < 0 else "LATE") if abs(dt) > .19 else "MISS"
            return
        self.distance = round(146 - error * 53 - abs(dt) * 260 + dy * .4)
        self.side = dt * 6 + dx / 165
        self.origin = x, y
        self.phase, self.time, self.swing = "flight", 0., 0.
        if abs(self.side) > .9:
            self.result = "FOUL"
        elif self.distance >= 100:
            self.result = "HOME RUN"
            self.hr += 1
        else:
            self.result = "IN PLAY"

    def update(self, seconds: float) -> None:
        """進行中の投球を完了し、規定球数で結果を表示する。"""
        self.time += seconds
        if self.phase == "pitch" and self.time > self.duration + .22:
            if self.swing == -2.:
                self.result = "TAKE"
            self.phase, self.time = "result", 0.
        elif self.phase == "flight" and self.time > 1.55:
            self.phase, self.time = "result", 0.
        elif self.phase == "result" and self.time > 1.15:
            self.used += 1
            if self.used == self.limit:
                self.phase = "end"
            else:
                self.pitch()


def stadium() -> pg.Surface:
    """夕空、外野フェンス、ダイヤモンドを背景に描く。"""
    s = pg.Surface((W, H))
    for y in range(220):
        color = pg.Color("#9274b6").lerp("#ffca80", y / 220)
        pg.draw.line(s, color, (0, y), (W, y))
    pg.draw.circle(s, "#ffe49e", (723, 139), 49)
    for i in range(16):
        x = i * 75 - 60
        pg.draw.polygon(s, "#866183", [(x-120, 210), (x, 114+i*31 % 72), (x+120, 210)])
    s.fill("#438970", (0, 200, W, 440))
    for x in range(-500, 1600, 180):
        pg.draw.polygon(s, "#509b72", [(480+(x-480)*.26, 200),
                        (504+(x-480)*.26, 200), (x+90, H), (x, H)])
    for x in range(0, W, 64):
        pg.draw.rect(s, "#204554", (x, 189, 63, 35))
    pg.draw.line(s, GOLD, (0, 188), (W, 188), 5)
    pg.draw.polygon(s, "#c77750", [(480, 238), (839, 337), (480, 564), (121, 337)])
    pg.draw.polygon(s, "#60a970", [(480, 255), (777, 338), (480, 515), (183, 338)])
    pg.draw.ellipse(s, "#d88f60", (385, 279, 190, 40))
    pg.draw.ellipse(s, "#dc9463", (80, 486, 800, 260))
    for x in (0, W):
        pg.draw.line(s, CREAM, (480, 565), (x, 259), 4)
    pg.draw.polygon(s, CREAM, [(430, 534), (530, 534), (530, 552), (480, 576), (430, 552)])
    return s


def player(s: pg.Surface, x: int, y: int, size: int, shirt: str, lift: int) -> None:
    """オリジナルのロボット選手を足元から描く。"""
    def pt(a: float, b: float) -> tuple[int, int]:
        return round(x+a*size), round(y+b*size)

    for side in (-1, 1):
        pg.draw.line(s, INK, pt(0, -1.4), pt(.65*side, 0), size//2)
        pg.draw.circle(s, CREAM, pt(.65*side, 0), size//3)
    pg.draw.circle(s, shirt, pt(0, -1.65), size)
    pg.draw.circle(s, CREAM, pt(0, -1.65), size//3)
    pg.draw.circle(s, INK, pt(0, -3), size+3)
    pg.draw.circle(s, shirt, pt(0, -3), size)
    pg.draw.rect(s, INK, (*pt(-.68, -3.12), int(1.55*size), int(.77*size)), 0, size//4)
    for a in (-.24, .49):
        pg.draw.circle(s, "#83f3db", pt(a, -2.76), max(2, size//9))
    pg.draw.line(s, CREAM, pt(-1, -3.35), pt(1.15, -3.35), size//6)
    if lift:
        pg.draw.line(s, shirt, pt(.6, -2), pt(1, -lift), size//2)
        pg.draw.circle(s, CREAM, pt(1, -lift), size//3)


def main() -> None:
    """入力、描画、画面遷移を管理する。"""
    pg.init()
    s = pg.display.set_mode((W, H))
    pg.display.set_caption("Sunset Slugger | Group 02")
    bg = stadium()
    fonts = [pg.font.Font(None, n) for n in (23, 34, 64)]
    game = Derby()
    clock = pg.time.Clock()

    def text(msg: str, x: int, y: int, n: int = 0, color: str = CREAM) -> None:
        img = fonts[n].render(msg, True, color)
        s.blit(img, img.get_rect(center=(x, y)))

    running = True
    while running:
        game.update(min(clock.tick(60)/1000, .05))
        for e in pg.event.get():
            if e.type == pg.QUIT or (e.type == pg.KEYDOWN and e.key == pg.K_ESCAPE):
                running = False
            elif e.type == pg.MOUSEBUTTONDOWN and e.button == 1:
                game.click(e.pos)
        s.blit(bg, (0, 0))
        t = game.time
        player(s, 480, 299, 19, "#df5548", 4 if t < -.3 else 2)
        player(s, 225, 572, 65, "#437ac0", 0)
        pg.draw.rect(s, INK, (25, 18, 910, 62), border_radius=18)
        text(f"0{game.stage+1}   {game.name}", 156, 50, 1, GOLD)
        text(f"PITCH   {min(game.used+1, game.limit)} / {game.limit}", 462, 50, 1)
        text(f"HR   {game.hr} / {game.goal}", 780, 50, 1, GOLD)
        text("100 m", 480, 207)
        swing = game.swing != -2. and 0 <= t-game.swing < .3
        mx, my = game.aim if swing else pg.mouse.get_pos()
        if game.phase == "pitch":
            pg.draw.rect(s, CREAM, (365, 343, 240, 176), 2, 14)
            pg.draw.ellipse(s, GOLD, (mx-55, my-22, 110, 44), 3)
            pg.draw.circle(s, CREAM, (mx, my), 5)
        tip = (mx+64, my) if swing else (131, 249)
        pg.draw.line(s, INK, (255, 449), tip, 24)
        pg.draw.line(s, GOLD, (255, 449), tip, 17)
        pg.draw.circle(s, CREAM, (255, 449), 18)
        if game.phase in ("flight", "pitch") and t >= 0:
            if game.phase == "flight":
                k = min(t/1.55, 1)
                x0, y0 = game.origin
                x = round(x0+(480+410*game.side-x0)*k)
                y = round(y0+(535-3.2*game.distance-y0)*k-550*k*(1-k))
                r = round(20-15*k)
            else:
                x, y, r = game.ball(t)
            if game.phase == "pitch" and abs(t-game.duration) < .095:
                pg.draw.circle(s, GOLD, (x, y), r+6, 3)
            pg.draw.circle(s, INK, (x, y), r+2)
            pg.draw.circle(s, "white", (x, y), r)
            pg.draw.arc(s, "#ed5350", (x-r, y-r, r+4, 2*r), -1.2, 1.2, 2)
        pg.draw.rect(s, INK, (290, 588, 550, 40), border_radius=16)
        msg = "Aim with mouse   /   Click at the plate   /   Esc to quit"
        if game.phase == "result":
            msg = game.result
            if msg in ("HOME RUN", "IN PLAY", "FOUL"):
                msg += f"    {game.distance} m"
        text(msg, 565, 608, 1 if game.phase == "result" else 0, GOLD)
        if game.phase in ("start", "end"):
            title, action = "SUNSET SLUGGER", "Click to play"
            if game.phase == "end":
                if game.hr < game.goal:
                    title, action = "TRY AGAIN", "Click to retry"
                elif game.stage == 2:
                    title, action = "ALL CLEAR", "Click to play again"
                else:
                    title, action = "STAGE CLEAR", "Click for next stage"
            pg.draw.rect(s, INK, (207, 313, 546, 205), border_radius=24)
            text(title, 480, 368, 2, GOLD)
            text(f"Hit {game.goal} home runs in {game.limit} pitches", 480, 425, 1)
            text(action, 480, 474)
        pg.display.flip()
    pg.quit()


if __name__ == "__main__":
    main()

