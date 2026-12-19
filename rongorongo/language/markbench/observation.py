"""Interface shared by the inscriptions generator and the predictor."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Gap:
    line: int
    offset: int
    width: float
    upper_clearance: float


@dataclass(frozen=True)
class Inscription:
    lines: tuple[tuple[int, ...], ...]
    gaps: tuple[Gap, ...]


@dataclass(frozen=True)
class Mark:
    gap: int
    distance_from_left: float


@dataclass(frozen=True)
class Sample:
    inscription: Inscription
    marks: tuple[Mark, ...]
