from __future__ import annotations

from typing import TYPE_CHECKING, Any, Dict, List

import cairosvg
from mcp.server.fastmcp.utilities.types import Image

from ..circuit import Circuit, CircuitType, ResidualCurrentDevice
from .norm import ElectricalNorm

if TYPE_CHECKING:
    from ..board import DistributionBoard


class FrenchNorm(ElectricalNorm):
    """
    French NFC 15-100 electrical norm implementation
    """

    def __init__(self) -> None:
        self._circuits = {
            CircuitType.LIGHTING: {
                "breaker_rating": 16,  # A
                "estimated_load": 2,  # A
                "symbol": "L",
            },
            CircuitType.SOCKET: {
                "breaker_rating": 16,
                "estimated_load": 4,  # A
                "symbol": "S",
            },
        }

    @property
    def name(self) -> str:
        return "NFC 15-100"

    @property
    def country(self) -> str:
        return "FR"

    @property
    def min_rows(self) -> int:
        return 2

    @property
    def max_circuits_per_rcd(self) -> int:
        return 8

    @property
    def max_current_per_rcd(self) -> int:
        return 63

    def get_circuit_specs(self, circuit_type: CircuitType) -> Dict[str, Any]:
        return self._circuits.get(circuit_type, {})

    def get_rcd_for_circuits(self, circuits: List[Circuit]) -> ResidualCurrentDevice:
        total_current = sum(circuit.estimated_load for circuit in circuits)
        for rdc in self._get_rcd_specs():
            if total_current <= rdc["max_current"]:
                return ResidualCurrentDevice(
                    norm=self,
                    max_circuits=self.max_circuits_per_rcd,
                    max_current=rdc["max_current"],
                )

        raise ValueError("No suitable RCD found for the given circuits")

    def _get_rcd_specs(self) -> Dict[str, Any]:
        return [
            {
                "max_current": 25,  # A
            },
            {
                "max_current": 40,  # A
            },
            {
                "max_current": 63,  # A
            },
        ]

    def format_visual_representation(self, board: DistributionBoard) -> Image:
        def escape_svg(text: str) -> str:
            return (
                text.replace("&", "&amp;")
                .replace("<", "&lt;")
                .replace(">", "&gt;")
                .replace('"', "&quot;")
                .replace("'", "&apos;")
            )

        row_height = 180
        total_height = len(board.groups) * row_height + 100
        max_circuits = max(len(group.circuits) for group in board.groups)
        total_width = 100 * (max_circuits) + 180

        svg = f"""
<svg width="{total_width}" height="{total_height}" xmlns="http://www.w3.org/2000/svg">
  <style>
      .board-bg {{ fill: #EEEEEE; stroke: #979797; stroke-width: 2; }}
      .rcd-line {{ stroke: #4BA7DB; stroke-width: 4; }}
      .breaker {{ fill: #D3D3D3; stroke: #979797; stroke-width: 1; }}

      .center {{ text-anchor: middle; }}
      .label {{ font-family: sans-serif; font-size: 10px; }}
      .id {{ font-family: monospace; font-size: 12px; }}
      .rating {{ font-family: sans-serif; font-size: 14px; font-weight: bold; }}
      .title {{ font-family: sans-serif; font-size: 22px; font-weight: bold; }}
  </style>

  <!-- Board background -->
  <rect class="board-bg" x="10" y="10" width="{total_width}" height="{total_height - 20}" rx="5"/>

  <!-- Title -->
  <text class="title center" x="{total_width // 2}" y="40">{escape_svg(board.name)}</text>
"""

        y_offset = 80

        for group_idx, group in enumerate(board.groups):
            group_y = y_offset + group_idx * row_height

            svg += f"""
  <line class="rcd-line" x1="40" y1="{group_y + 20}" x2="{total_width - 40}" y2="{group_y + 20}"/>

  <!-- RCD -->
  <rect class="breaker" x="40" y="{group_y + 30}" width="80" height="80" rx="3"/>
  <text class="id center" x="80" y="{group_y + 50}">RCD</text>
  <text class="rating center" x="80" y="{group_y + 100}">{group.rcd.max_current}A</text>
"""
            x_offset = 160
            for i, circuit in enumerate(group.circuits):
                breaker_x = x_offset + i * 100

                circuit_name = f"{escape_svg(circuit.name) or 'Circuit'}"[:14]
                circuit_id = f"C{group_idx + 1}.{i + 1}"

                svg += f"""
  <!-- Breaker -->
  <rect class="breaker" x="{breaker_x}" y="{group_y + 30}" width="80" height="80" rx="3"/>
  <text class="id center" x="{breaker_x + 40}" y="{group_y + 50}">{circuit_id}</text>
  <text class="label center" x="{breaker_x + 40}" y="{group_y + 70}">{circuit_name}</text>
  <text class="rating center" x="{breaker_x + 40}" y="{group_y + 100}">{circuit.breaker_rating}A</text>
  <text class="rating center" x="{breaker_x + 40}" y="{group_y + 130}">{circuit.symbol}</text>
"""

        svg += """
</svg>
"""

        png = cairosvg.svg2png(
            bytestring=svg.encode("utf-8"),
            dpi=300,
            output_width=1600,
            output_height=total_height * 2,
        )
        return Image(data=png, format="png")
