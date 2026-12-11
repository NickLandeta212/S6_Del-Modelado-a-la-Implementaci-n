"""Lectura del archivo CSV: valida cada línea y carga solo los registros válidos."""
from __future__ import annotations

import csv
from typing import Optional

from .errores import ErrorValidacion
from .gestor_clientes import GestorClientes
from .resultado_carga import ResultadoCarga
from .validador_cliente import ValidadorCliente


class CargadorCSV:
    def __init__(self, validador: Optional[ValidadorCliente] = None) -> None:
        self._validador = validador or ValidadorCliente()

    def cargar(self, ruta: str, gestor: GestorClientes) -> ResultadoCarga:
        """Carga el CSV en el gestor. Las líneas inválidas se reportan, no detienen la carga.

        Puede lanzar OSError / UnicodeDecodeError si el archivo no se puede leer.
        """
        resultado = ResultadoCarga()
        with open(ruta, encoding="utf-8-sig", newline="") as archivo:
            # Se lee línea por línea: un error (p. ej. una comilla sin cerrar) afecta
            # solo a su propia línea y no a las siguientes.
            for numero, linea in enumerate(archivo, start=1):
                linea = linea.rstrip("\r\n")
                if not linea.strip():  # línea en blanco
                    continue
                try:
                    campos = next(csv.reader([linea]))
                except csv.Error as error:
                    resultado.registrar_error(numero, linea, f"CSV mal formado: {error}")
                    continue

                if numero == 1 and campos[0].strip().lower() == "id":  # encabezado
                    continue

                try:
                    cliente = self._validador.validar(campos)
                    gestor.agregar(cliente)
                except ErrorValidacion as error:
                    resultado.registrar_error(numero, linea, "; ".join(error.motivos))
                else:
                    resultado.registrar_valido(normalizado=campos[3].strip() != cliente.ciudad)
        return resultado
