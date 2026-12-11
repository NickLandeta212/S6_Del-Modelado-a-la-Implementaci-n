"""Resultado de una carga de CSV: contadores y registros inválidos."""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class ErrorRegistro:
    linea: int
    contenido: str
    motivo: str


@dataclass
class ResultadoCarga:
    total_lineas: int = 0
    validos: int = 0
    normalizados: int = 0
    errores: list[ErrorRegistro] = field(default_factory=list)

    @property
    def invalidos(self) -> int:
        return len(self.errores)

    def registrar_valido(self, normalizado: bool = False) -> None:
        self.total_lineas += 1
        self.validos += 1
        if normalizado:
            self.normalizados += 1

    def registrar_error(self, linea: int, contenido: str, motivo: str) -> None:
        self.total_lineas += 1
        self.errores.append(ErrorRegistro(linea, contenido, motivo))

    def resumen(self) -> str:
        return (
            f"Líneas procesadas : {self.total_lineas}\n"
            f"Registros válidos : {self.validos}\n"
            f"Registros inválidos: {self.invalidos} (ignorados)\n"
            f"Ciudades normalizadas (mayúsculas/minúsculas): {self.normalizados}"
        )
