from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from ..norm import ElectricalNorm


@dataclass
class ResidualCurrentDevice:
    """
    Represents a Residual Current Device (RCD) for protecting circuits
    """

    norm: ElectricalNorm
    max_circuits: int
    max_current: int


class CircuitType(Enum):
    """
    Supported circuit types
    """

    LIGHTING = "lighting"
    SOCKET = "socket"


@dataclass
class Circuit:
    """
    Represents a circuit in a distribution board
    """

    type: CircuitType
    norm: ElectricalNorm
    name: Optional[str] = None

    def __post_init__(self) -> None:
        specs = self.norm.get_circuit_specs(self.type)
        if not specs:
            raise ValueError(
                f"Circuit type '{self.type.value}' not supported by {self.norm.name}"
            )

        self.breaker_rating: int = specs["breaker_rating"]
        self.estimated_load: int = specs["estimated_load"]
        self.symbol: str = specs["symbol"]
