"""担当1の拡張機能。"""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from core.puyo_board import PuyoBoard


def on_lock(board: "PuyoBoard") -> None:
    """分離落下後のぷよ盤面を受け取る。"""
    # TODO: 4連結消去、連鎖処理、クイックターン、回転補正
    pass
