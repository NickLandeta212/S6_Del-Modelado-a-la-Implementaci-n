"""Interfaz de consola del sistema."""
from __future__ import annotations

from typing import Callable, Optional

from .cargador_csv import CargadorCSV
from .cliente import Cliente
from .gestor_clientes import GestorClientes
from .resultado_carga import ResultadoCarga


class MenuConsola:
    LIMITE_PANTALLA = 20  # filas que se muestran antes de preguntar si se ven todas

    def __init__(
        self,
        cargador: CargadorCSV,
        ruta_csv: str = "clientes.csv",
        entrada: Callable[[str], str] = input,
        salida: Callable[[str], None] = print,
    ) -> None:
        self._gestor = GestorClientes()
        self._cargador = cargador
        self._ruta_csv = ruta_csv
        self._entrada = entrada
        self._salida = salida
        self._resultado: Optional[ResultadoCarga] = None

    # ------------------------------------------------------------------ menú
    def ejecutar(self) -> None:
        acciones = {
            "1": self._cargar_csv,
            "2": self._buscar_por_id,
            "3": self._listar_por_ciudad,
            "4": self._listar_por_edad,
            "5": self._ver_invalidos,
        }
        while True:
            self._salida(
                "\n===== GESTIÓN DE CLIENTES =====\n"
                "1. Cargar archivo CSV\n"
                "2. Buscar cliente por ID\n"
                "3. Listar clientes por ciudad\n"
                "4. Listar clientes ordenados por edad (menor a mayor)\n"
                "5. Ver registros inválidos\n"
                "0. Salir"
            )
            opcion = self._entrada("Seleccione una opción: ").strip()
            if opcion == "0":
                self._salida("Hasta luego.")
                return
            accion = acciones.get(opcion)
            if accion is None:
                self._salida("Opción no válida.")
            elif opcion != "1" and self._resultado is None:
                self._salida("Primero debe cargar el archivo CSV (opción 1).")
            else:
                accion()

    # --------------------------------------------------------------- acciones
    def _cargar_csv(self) -> None:
        ruta = self._entrada(f"Ruta del CSV [{self._ruta_csv}]: ").strip() or self._ruta_csv
        nuevo = GestorClientes()  # recargar no duplica datos ni pierde lo anterior si falla
        try:
            resultado = self._cargador.cargar(ruta, nuevo)
        except (OSError, UnicodeDecodeError) as error:
            self._salida(f"No se pudo leer el archivo '{ruta}': {error}")
            return
        self._gestor, self._resultado, self._ruta_csv = nuevo, resultado, ruta
        self._salida("\nCarga finalizada.\n" + self._resultado.resumen())

    def _buscar_por_id(self) -> None:
        texto = self._entrada("ID del cliente: ").strip()
        if not texto.isdigit():
            self._salida("El ID debe ser un número entero.")
            return
        cliente = self._gestor.buscar_por_id(int(texto))
        self._salida(str(cliente) if cliente else f"No existe un cliente válido con ID {texto}.")

    def _listar_por_ciudad(self) -> None:
        ciudad = self._entrada("Ciudad: ").strip()
        if not ciudad:
            self._salida("Debe indicar una ciudad.")
            return
        clientes = self._gestor.listar_por_ciudad(ciudad)
        if not clientes:
            self._salida(
                f"No hay clientes en '{ciudad}'. Ciudades disponibles: "
                + ", ".join(self._gestor.ciudades())
            )
            return
        self._mostrar_lista(f"Clientes de {clientes[0].ciudad}", clientes)

    def _listar_por_edad(self) -> None:
        self._mostrar_lista("Clientes ordenados por edad", self._gestor.listar_por_edad())

    def _ver_invalidos(self) -> None:
        errores = self._resultado.errores if self._resultado else []
        filas = [f"Línea {e.linea:>4} | {e.contenido or '(vacía)'} -> {e.motivo}" for e in errores]
        self._mostrar_filas(f"Registros inválidos ({len(filas)})", filas)

    # ------------------------------------------------------------- impresión
    def _mostrar_lista(self, titulo: str, clientes: list[Cliente]) -> None:
        filas = [
            f"{c.id:>5} | {c.nombre:<16} | {c.email:<32} | {c.ciudad:<11} | {c.edad:>3}"
            for c in clientes
        ]
        encabezado = f"{'ID':>5} | {'Nombre':<16} | {'Email':<32} | {'Ciudad':<11} | {'Edad':>3}"
        self._mostrar_filas(f"{titulo} ({len(filas)})", filas, encabezado)

    def _mostrar_filas(self, titulo: str, filas: list[str], encabezado: str = "") -> None:
        self._salida(f"\n--- {titulo} ---")
        if not filas:
            self._salida("(sin registros)")
            return
        if encabezado:
            self._salida(encabezado)
            self._salida("-" * len(encabezado))
        self._salida("\n".join(filas[: self.LIMITE_PANTALLA]))
        restantes = filas[self.LIMITE_PANTALLA:]
        if restantes:
            resp = self._entrada(f"... quedan {len(restantes)} más. ¿Mostrarlos? (s/N): ")
            if resp.strip().lower() in ("s", "si", "sí"):
                self._salida("\n".join(restantes))
