"""Almacén en memoria de clientes con índices para consultas rápidas."""
from __future__ import annotations

import unicodedata
from typing import Optional

from .cliente import Cliente
from .errores import ClienteDuplicadoError


def _clave(texto: str) -> str:
    """Clave de búsqueda: sin tildes y sin distinguir mayúsculas."""
    sin_tildes = unicodedata.normalize("NFD", texto)
    sin_tildes = "".join(c for c in sin_tildes if unicodedata.category(c) != "Mn")
    return sin_tildes.strip().casefold()


class GestorClientes:
    def __init__(self) -> None:
        self._por_id: dict[int, Cliente] = {}
        self._por_ciudad: dict[str, list[Cliente]] = {}
        self._ordenados_edad: Optional[list[Cliente]] = None  # caché

    def agregar(self, cliente: Cliente) -> None:
        if cliente.id in self._por_id:
            raise ClienteDuplicadoError(cliente.id)
        self._por_id[cliente.id] = cliente
        self._por_ciudad.setdefault(_clave(cliente.ciudad), []).append(cliente)
        self._ordenados_edad = None

    def buscar_por_id(self, id_cliente: int) -> Optional[Cliente]:
        return self._por_id.get(id_cliente)

    def listar_por_ciudad(self, ciudad: str) -> list[Cliente]:
        return list(self._por_ciudad.get(_clave(ciudad), []))

    def listar_por_edad(self) -> list[Cliente]:
        """Todos los clientes de menor a mayor edad (desempate por ID)."""
        if self._ordenados_edad is None:
            self._ordenados_edad = sorted(self._por_id.values(), key=lambda c: (c.edad, c.id))
        return list(self._ordenados_edad)

    def ciudades(self) -> list[str]:
        return sorted({lista[0].ciudad for lista in self._por_ciudad.values()})

    def total(self) -> int:
        return len(self._por_id)
