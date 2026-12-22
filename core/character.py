"""背景と立ち絵の安全な読み込み、およびキャラクター表示。"""

import pygame as pg

import settings as cfg


def load_image(key: str, size: tuple[int, int]) -> pg.Surface | None:
    """設定の画像を指定サイズで読み込み、失敗時は None を返す。"""
    try:
        image = pg.image.load(cfg.ASSETS[key]).convert_alpha()
        if key != "background":
            # 立ち絵は縦横比を保って枠に収める。
            size = image.get_rect().fit(pg.Rect((0, 0), size)).size
        return pg.transform.smoothscale(image, size)
    except (KeyError, OSError, ValueError, pg.error):
        return None


class CharacterView:
    """名前と画像キーを組にして立ち絵を表示する。"""

    def __init__(self, name: str, image_key: str) -> None:
        """初期表示するキャラクターを設定する。"""
        self.set_character(name, image_key)

    def set_character(self, name: str, image_key: str) -> None:
        """キャラクター変更時だけ画像を読み直す。"""
        self.name = name
        self.image_key = image_key
        self.image = load_image(image_key, (232, 310))

    def draw(self, screen: pg.Surface, center_x: int) -> None:
        """足元を揃えて立ち絵を描き、未配置なら代わりに仮の枠を描く。"""
        if self.image is not None:
            rect = self.image.get_rect(midbottom=(center_x, 510))
            screen.blit(self.image, rect)
        else:
            frame = pg.Rect(center_x - 106, 214, 212, 296)
            pg.draw.rect(screen, cfg.WHITE, frame, border_radius=32)
            pg.draw.rect(screen, cfg.NAVY, frame, 3, border_radius=32)
            pg.draw.circle(screen, cfg.SKY, (center_x, 319), 52)
            body = pg.Rect(center_x - 80, 380, 160, 96)
            pg.draw.ellipse(screen, cfg.SKY, body)
