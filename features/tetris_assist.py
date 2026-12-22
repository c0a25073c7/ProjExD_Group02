"""担当3の拡張機能。"""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from core.tetris_board import TetrisBoard


def on_spawn(board: "TetrisBoard") -> None:
    """生成直後のテトリミノを受け取る。"""
    # TODO: Hold、Next 複数予告、ゴースト、7-Bag、SRS キック
    pass
