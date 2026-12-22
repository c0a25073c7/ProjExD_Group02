"""担当2の拡張機能。"""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from core.board_base import BoardBase


def on_lock(board: "BoardBase", lines: int) -> None:
    """固定後の盤面と消去行数を受け取る。"""
    # TODO: スコア計算、連鎖・消去ボーナス、ランキング保存
    pass
