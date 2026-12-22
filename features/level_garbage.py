"""担当4の拡張機能。"""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from core.board_base import BoardBase


def on_lock(board: "BoardBase", lines: int) -> None:
    """固定後の盤面と消去行数を受け取る。"""
    # TODO: レベル、落下速度の変更、おじゃま送出・相殺
    pass
