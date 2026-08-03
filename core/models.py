from dataclasses import dataclass, field
from typing import Dict, List, Literal, Optional

@dataclass
class Restriccion:
    coeffs: Dict[str, float]  # Ej: {"x1": 2.0, "x2": 3.0}
    signo: Literal["<=", ">=", "="]
    rhs: float                # Right-Hand Side (Lado derecho)

@dataclass
class ProblemaPL:
    tipo: Literal["max", "min"]
    objetivo: Dict[str, float]  # Ej: {"x1": 3.0, "x2": 5.0}
    restricciones: List[Restriccion]

@dataclass
class Punto2D:
    x: float
    y: float
    z: float = 0.0

@dataclass
class ResultadoSolucion:
    estado: Literal["OPTIMO", "NO_ACOTADO", "INFACTIBLE", "ERROR"]
    punto_optimo: Optional[Dict[str, float]] = None
    valor_z: Optional[float] = None
    vertices_factibles: List[Punto2D] = field(default_factory=list)
    mensaje: str = ""