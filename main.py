"""Punto de entrada.

Uso:
    python main.py                 # menú interactivo
    python main.py --csv otro.csv  # otro archivo
    python main.py --demo          # recorrido automático (para la demo)
"""
from __future__ import annotations

import argparse
import os
import sys

from sistema_clientes.cargador_csv import CargadorCSV
from sistema_clientes.menu_consola import MenuConsola

RUTA_POR_DEFECTO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "clientes.csv")

# Entradas que "teclea" el modo demo: cargar, buscar (existente, inválido, inexistente),
# listar por ciudad (en minúscula), ordenar por edad y ver inválidos.
GUION_DEMO = [
    "2",                    # antes de cargar: el sistema avisa
    "1", "",                # carga el CSV (ruta por defecto)
    "2", "1001",            # cliente existente
    "2", "1960",            # ID de un registro inválido (nombre vacío)
    "2", "9999",            # ID inexistente
    "2", "abc",             # entrada no numérica
    "3", "quito", "n",      # listado por ciudad, sin importar mayúsculas
    "3", "Atlantis",        # ciudad inexistente
    "4", "s",               # ordenado por edad, mostrando todo
    "5", "n",               # registros inválidos
    "1", "no_existe.csv",   # archivo inexistente: no debe fallar
    "0",
]


def _entrada_demo():
    guion = iter(GUION_DEMO)

    def entrada(prompt: str) -> str:
        valor = next(guion)
        print(prompt + valor)
        return valor

    return entrada


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description="Gestión de clientes desde CSV")
    parser.add_argument("--csv", default=RUTA_POR_DEFECTO, help="ruta del archivo CSV")
    parser.add_argument("--demo", action="store_true", help="ejecuta un recorrido automático")
    args = parser.parse_args(argv)

    try:  # evita errores de acentos en consolas Windows
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, OSError):
        pass

    menu = MenuConsola(
        CargadorCSV(),
        ruta_csv=args.csv,
        entrada=_entrada_demo() if args.demo else input,
    )
    try:
        menu.ejecutar()
    except (KeyboardInterrupt, EOFError):
        print("\nSesión terminada.")


if __name__ == "__main__":
    main()
