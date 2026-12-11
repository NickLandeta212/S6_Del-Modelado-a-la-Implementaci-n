"""Entidad de dominio: Cliente."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Cliente:
    id: int
    nombre: str
    email: str
    ciudad: str
    edad: int

    def __str__(self) -> str:
        return f"[{self.id}] {self.nombre} | {self.email} | {self.ciudad} | {self.edad} años"
