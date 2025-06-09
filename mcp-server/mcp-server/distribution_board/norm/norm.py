from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, Any, Dict, List

if TYPE_CHECKING:
    from mcp.server.fastmcp.utilities.types import Image

    from ..board import DistributionBoard
    from ..circuit import Circuit, CircuitType, ResidualCurrentDevice


class ElectricalNorm(ABC):
    """
    Abstract base class for electrical norms
    """

    @property
    @abstractmethod
    def name(self) -> str:
        """
        Name of the electrical norm (e.g., 'NFC 15-100')
        """
        ...

    @property
    @abstractmethod
    def country(self) -> str:
        """
        Country code (e.g., 'FR', 'UK', 'US')
        """
        ...

    @property
    @abstractmethod
    def min_rows(self) -> int:
        """
        Minimum number of rows required in the distribution board
        """
        ...

    @property
    @abstractmethod
    def max_circuits_per_rcd(self) -> int:
        """
        Maximum number of circuits allowed per Residual Current Device (RCD)
        """
        ...

    @property
    @abstractmethod
    def max_current_per_rcd(self) -> int:
        """
        Maximum current rating for an RCD
        """
        ...

    @abstractmethod
    def get_circuit_specs(self, circuit_type: CircuitType) -> Dict[str, Any]:
        """
        Get specifications for a circuit type
        """
        ...

    @abstractmethod
    def get_rcd_for_circuits(self, circuits: List[Circuit]) -> ResidualCurrentDevice:
        """
        Get the appropriate RCD for a given row of circuits
        """
        ...

    @abstractmethod
    def _get_rcd_specs(self) -> Dict[str, Any]:
        """
        Get RCD specifications for this norm
        """
        ...

    @abstractmethod
    def format_visual_representation(self, board: DistributionBoard) -> Image:
        """
        Generate country-specific visual representation
        """
        ...
