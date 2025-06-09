# ruff: noqa: E402, F401
from typing import Any, Dict, List

from mcp.server.fastmcp import FastMCP

from .board import DistributionBoard
from .norm import FrenchNorm

mcp = FastMCP(name="distribution-board")

current_norm = FrenchNorm()

# Board storage
boards: Dict[str, DistributionBoard] = {}
board_counter = 0

# This import is the bottom of the file to avoid circular imports
from .tools import (
    create_board,
    create_board_image,
)
