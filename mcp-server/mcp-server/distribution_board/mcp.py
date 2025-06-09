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


@mcp.list_tools()
def list_tools() -> List[Any]:
    return [
        {
            "name": "create_board",
            "description": "Create a new distribution board following French NFC 15-100 norm",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "Name of the distribution board",
                    },
                    "circuits": {
                        "type": "array",
                        "description": "List of circuits to add to the board",
                        "items": {
                            "type": "object",
                            "properties": {
                                "type": {
                                    "type": "string",
                                    "enum": ["LIGHTING", "SOCKET"],
                                    "description": "Type of circuit (LIGHTING or SOCKET)",
                                },
                                "name": {
                                    "type": "string",
                                    "description": "Optional name for the circuit",
                                },
                            },
                            "required": ["type"],
                        },
                    },
                    "norm": {
                        "type": "string",
                        "enum": ["FR"],
                        "default": "FR",
                        "description": "Electrical norm to use (currently only FR supported)",
                    },
                },
                "required": ["name", "circuits"],
            },
        }
    ]


# This import is the bottom of the file to avoid circular imports
from .tools import (
    create_board,
)
