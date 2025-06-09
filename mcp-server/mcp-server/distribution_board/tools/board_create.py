from typing import Any, Dict, List, Literal
from uuid import uuid4

from ..board import DistributionBoard
from ..circuit import CircuitType
from ..mcp import boards, mcp
from ..norm import FrenchNorm


@mcp.tool()
async def create_board(
    name: str,
    circuits: List[Dict[str, Any]],
    norm: Literal["FR"] = "FR",
) -> Dict[str, Any]:
    """
    Create a new distribution board following French NFC 15-100 norm.

    Args:
        name: Name of the distribution board
        lighting_circuits: Number of lighting circuits
        socket_circuits: Number of socket circuits
        main_breaker_rating: Main breaker rating in Amperes (40, 63, or 90)

    Returns:
        Board information including ID and visual representation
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
            "visual": board.generate_visual(),
        }
    }
