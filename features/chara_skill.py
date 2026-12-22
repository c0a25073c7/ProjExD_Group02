"""担当5の拡張機能。"""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from core.board_base import BoardBase


def on_lock(board: "BoardBase", lines: int) -> None:
    """固定後の盤面と消去行数を受け取る。"""
    # TODO: 表情連動、カットイン、ゲージ、固有スキル
    pass
