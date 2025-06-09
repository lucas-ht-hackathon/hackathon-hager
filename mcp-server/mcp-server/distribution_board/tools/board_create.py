from typing import Annotated, Any, Dict, List, Literal, Optional
from uuid import uuid4

from pydantic import Field
from typing_extensions import TypedDict

from ..board import DistributionBoard
from ..circuit import CircuitType
from ..mcp import boards, mcp
from ..norm import FrenchNorm


class CircuitParam(TypedDict):
    """
    Circuit configuration with type and optional name.
    """

    type: Annotated[
        CircuitType,
        Field(
            description="Circuit type (LIGHTING, SOCKET)",
            examples=["LIGHTING", "SOCKET"],
        ),
    ]
    name: Annotated[
        Optional[str],
        Field(
            description="Optional circuit identifier",
            examples=["Kitchen Lights", "Living Room Outlets"],
        ),
    ]


@mcp.tool(
    name="create_board",
    description="Create an electrical distribution board with automatic RCD grouping, circuit protection, and compliance validation according to specified norms.",
)
async def create_board(
    name: Annotated[
        str,
        Field(
            description="Distribution board name or location identifier",
            min_length=1,
            max_length=100,
            examples=[
                "Main House Board",
                "Office Floor 1",
                "Workshop Panel",
            ],
        ),
    ],
    circuits: Annotated[
        List[CircuitParam],
        Field(
            description="List of circuits to include in the board. Each circuit automatically gets appropriate protection based on type.",
            min_length=0,
            max_length=100,
            examples=[
                [
                    {"type": "LIGHTING", "name": "Kitchen Lights"},
                    {"type": "SOCKET", "name": "Kitchen Outlets"},
                ]
            ],
        ),
    ],
    norm: Annotated[
        Literal["FR"],
        Field(description="Electrical standard to follow. 'FR' = French NFC 15-100"),
    ] = "FR",
) -> Dict[str, Any]:
    """
    Create a distribution board with specified circuits following electrical norms.

    Returns:
        Dict with board_id, board_info, and visual representation, or error message.
    """

    match norm:
        case "FR":
            current_norm = FrenchNorm()
        case _:
            return {"error": {"message": "Unsupported norm."}}

    board = DistributionBoard(name=name, norm=current_norm)

    try:
        for circuit in circuits:
            circuit_type = CircuitType(circuit.get("type", None))
            name = circuit.get("name", None)
            board.add_circuit(circuit_type, name=name)
    except ValueError as e:
        return {"error": {"message": "Invalid circuit configuration: " + str(e)}}

    board_id = uuid4().hex()
    boards[board_id] = board

    return {
        "data": {
            "board_id": board_id,
            "board_info": board.to_dict(),
            "board_visual": board.generate_visual(),
        }
    }
