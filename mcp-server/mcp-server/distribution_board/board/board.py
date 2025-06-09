from __future__ import annotations

import itertools
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Dict, List, Optional

from ..circuit import Circuit, CircuitType, ResidualCurrentDevice

if TYPE_CHECKING:
    from mcp.server.fastmcp.utilities.types import Image

    from ..norm import ElectricalNorm


@dataclass
class DistributionBoardRow:
    """
    Represents a row in a distribution board containing circuits and an RCD
    """

    circuits: List[Circuit]
    rcd: ResidualCurrentDevice

    @property
    def breaker_rating(self) -> int:
        """
        Calculate the total breaker rating for the group
        """
        return sum(circuit.breaker_rating for circuit in self.circuits)


@dataclass
class DistributionBoard:
    name: str
    norm: ElectricalNorm
    circuits: List[Circuit] = field(default_factory=list)
    groups: List[DistributionBoardRow] = field(default_factory=list)

    def add_circuit(
        self, circuit_type: CircuitType, name: Optional[str] = None
    ) -> None:
        """
        Add a circuit to the distribution board
        """

        circuit = Circuit(type=circuit_type, norm=self.norm, name=name)
        self.circuits.append(circuit)
        self._build_groups()

    def remove_circuit(
        self, circuit_type: CircuitType, quantity: Optional[int] = None
    ) -> None:
        """
        Remove a specified quantity of circuits of a given type from the board
        """

        if not quantity or quantity <= 0:
            raise ValueError("Quantity must be a positive integer")

        for _ in range(quantity):
            for i, circuit in enumerate(self.circuits):
                if circuit.type == circuit_type:
                    self.circuits.pop(i)
                    break
        self._build_groups()

    def _build_groups(self) -> None:
        """
        Build rows of circuits and RCDs based on the norm requirements

        TODO: Implement logic to handle max current
        """

        if not self.circuits:
            return []

        circuits = self._group_circuits_by_name()
        groups: List[DistributionBoardRow] = []

        total_circuits = len(circuits)
        max_circuits_per_row = self.norm.max_circuits_per_rcd
        min_rows = max(min(self.norm.min_rows, total_circuits), 1)

        optimal_rows = max(
            min_rows,
            (total_circuits + max_circuits_per_row - 1) // max_circuits_per_row,
        )
        base_circuits_per_row = total_circuits // optimal_rows
        remainder = total_circuits % optimal_rows

        circuit_index = 0
        for row_index in range(optimal_rows):
            # Some rows get one extra circuit if there's a remainder
            circuits_in_this_row = base_circuits_per_row + (
                1 if row_index < remainder else 0
            )

            row_circuits = circuits[
                circuit_index : circuit_index + circuits_in_this_row
            ]
            circuit_index += circuits_in_this_row

            rcd = self.norm.get_rcd_for_circuits(row_circuits)
            groups.append(DistributionBoardRow(circuits=row_circuits, rcd=rcd))

        self.groups = groups

    def _group_circuits_by_name(self) -> List[Circuit]:
        """
        Helper method to group circuits by name
        """

        groups: Dict[str, List[Circuit]] = {}

        for circuit in self.circuits:
            if circuit.name not in groups:
                groups[circuit.name] = []
            groups[circuit.name].append(circuit)

        # Flatten the groups
        return list(itertools.chain.from_iterable(groups.values()))

    def to_dict(self) -> Dict:
        """
        Convert board to dictionary
        """

        return {
            "name": self.name,
            "norm": {
                "name": self.norm.name,
                "country": self.norm.country,
            },
            "total_circuits": len(self.circuits),
            "total_groups": len(self.groups),
            "groups": [
                {
                    "breaker_rating": group.breaker_rating,
                    "total_circuits": len(group.circuits),
                    "rcd": {
                        "max_circuits": group.rcd.max_circuits,
                        "max_current": group.rcd.max_current,
                    },
                    "circuits": [
                        {
                            "type": circuit.type.value,
                            "name": circuit.name,
                            "breaker_rating": circuit.breaker_rating,
                            "estimated_load": circuit.estimated_load,
                            "symbol": circuit.symbol,
                        }
                        for circuit in group.circuits
                    ],
                }
                for group in self.groups
            ],
        }

    def generate_visual(self) -> Image:
        """
        Generate visual representation using norm-specific formatting
        """

        return self.norm.format_visual_representation(self)
