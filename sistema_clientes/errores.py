"""Excepciones del sistema."""
from __future__ import annotations


class ErrorValidacion(Exception):
    """Un registro del CSV no cumple las reglas de validación."""

    def __init__(self, motivos: list[str]) -> None:
        self.motivos = list(motivos)
        super().__init__("; ".join(self.motivos))


class ClienteDuplicadoError(ErrorValidacion):
    """Ya existe un cliente cargado con el mismo ID."""

    def __init__(self, id_cliente: int) -> None:
        super().__init__([f"ID duplicado ({id_cliente})"])
