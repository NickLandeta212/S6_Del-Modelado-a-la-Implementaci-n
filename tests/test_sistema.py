"""Pruebas del sistema. Ejecutar:  python -m unittest discover -s tests -v"""
import csv
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sistema_clientes.cargador_csv import CargadorCSV  # noqa: E402
from sistema_clientes.cliente import Cliente  # noqa: E402
from sistema_clientes.errores import ClienteDuplicadoError, ErrorValidacion  # noqa: E402
from sistema_clientes.gestor_clientes import GestorClientes  # noqa: E402
from sistema_clientes.menu_consola import MenuConsola  # noqa: E402
from sistema_clientes.validador_cliente import ValidadorCliente  # noqa: E402

RUTA_CSV = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "clientes.csv")


class TestValidador(unittest.TestCase):
    def setUp(self):
        self.v = ValidadorCliente()

    def test_registro_valido_normaliza_ciudad(self):
        c = self.v.validar(["1", "Ana Torres", "ana@correo.com", "manta", "30", ""])
        self.assertEqual(c, Cliente(1, "Ana Torres", "ana@correo.com", "Manta", 30))

    def test_errores_detectados(self):
        casos = {
            "nombre vacío": ["1", "", "a@b.com", "Quito", "30"],
            "email vacío": ["1", "Ana", "", "Quito", "30"],
            "email inválido": ["1", "Ana", "ana.com", "Quito", "30"],
            "ciudad vacía": ["1", "Ana", "a@b.com", "", "30"],
            "edad texto": ["1", "Ana", "a@b.com", "Quito", "abc"],
            "edad negativa": ["1", "Ana", "a@b.com", "Quito", "-5"],
            "edad fuera de rango": ["1", "Ana", "a@b.com", "Quito", "300"],
            "id inválido": ["x", "Ana", "a@b.com", "Quito", "30"],
            "campo extra": ["1", "Ana", "a@b.com", "Quito", "30", "dato_invalido"],
            "línea incompleta": ["1", "Ana"],
            "solo id": ["1", "", "", "", "", ""],
            "vacía": [],
        }
        for nombre, campos in casos.items():
            with self.subTest(nombre):
                with self.assertRaises(ErrorValidacion):
                    self.v.validar(campos)


class TestGestor(unittest.TestCase):
    def setUp(self):
        self.g = GestorClientes()
        for c in [
            Cliente(3, "C", "c@x.com", "Quito", 40),
            Cliente(1, "A", "a@x.com", "Quito", 20),
            Cliente(2, "B", "b@x.com", "Manta", 20),
        ]:
            self.g.agregar(c)

    def test_buscar_por_id(self):
        self.assertEqual(self.g.buscar_por_id(2).nombre, "B")
        self.assertIsNone(self.g.buscar_por_id(99))

    def test_listar_por_ciudad_sin_importar_mayusculas(self):
        self.assertEqual({c.id for c in self.g.listar_por_ciudad("quito")}, {1, 3})
        self.assertEqual(self.g.listar_por_ciudad("Loja"), [])

    def test_orden_por_edad_menor_a_mayor(self):
        self.assertEqual([c.id for c in self.g.listar_por_edad()], [1, 2, 3])

    def test_orden_se_actualiza_al_agregar(self):
        self.g.listar_por_edad()
        self.g.agregar(Cliente(4, "D", "d@x.com", "Loja", 18))
        self.assertEqual(self.g.listar_por_edad()[0].id, 4)

    def test_id_duplicado(self):
        with self.assertRaises(ClienteDuplicadoError):
            self.g.agregar(Cliente(1, "Z", "z@x.com", "Loja", 50))


class TestCarga(unittest.TestCase):
    def test_csv_real_contra_conteo_independiente(self):
        """Conteo propio (sin usar el validador) de las filas buenas del CSV entregado."""
        esperados = 0
        quito = 0
        with open(RUTA_CSV, encoding="utf-8", newline="") as f:
            for fila in csv.DictReader(f):
                ok = (
                    fila["nombre"] and fila["email"] and fila["ciudad"]
                    and fila["edad"].isdigit() and not fila["extra"]
                )
                esperados += bool(ok)
                quito += bool(ok and fila["ciudad"].lower() == "quito")
        g = GestorClientes()
        r = CargadorCSV().cargar(RUTA_CSV, g)
        self.assertEqual(r.validos, esperados)
        self.assertEqual(g.total(), esperados)
        self.assertEqual(r.validos + r.invalidos, 1000)
        self.assertEqual(len(g.listar_por_ciudad("QUITO")), quito)
        edades = [c.edad for c in g.listar_por_edad()]
        self.assertEqual(edades, sorted(edades))
        self.assertTrue(g.ciudades() == sorted(set(g.ciudades())) and len(g.ciudades()) == 8)

    def test_archivo_con_lineas_rotas_no_falla(self):
        contenido = (
            "id,nombre,email,ciudad,edad\n"
            "1,Ana,ana@x.com,quito,30\n"
            "\n"
            "2,Solo\n"
            '3,"Comillas sin cerrar,a@x.com,Quito,20\n'
            "1,Repetido,r@x.com,Quito,22\n"
            "4,Luis,luis@x.com,Loja,41\n"
        )
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8") as t:
            t.write(contenido)
        try:
            g = GestorClientes()
            r = CargadorCSV().cargar(t.name, g)
        finally:
            os.unlink(t.name)
        self.assertEqual(sorted(c.id for c in g.listar_por_edad()), [1, 4])
        self.assertGreaterEqual(r.invalidos, 2)
        self.assertTrue(any("duplicado" in e.motivo.lower() for e in r.errores))

    def test_archivo_inexistente_lanza_oserror(self):
        with self.assertRaises(OSError):
            CargadorCSV().cargar("no_existe.csv", GestorClientes())


class TestMenu(unittest.TestCase):
    def _correr(self, entradas):
        it = iter(entradas)
        salida = []
        MenuConsola(CargadorCSV(), RUTA_CSV, entrada=lambda _p: next(it), salida=salida.append).ejecutar()
        return "\n".join(salida)

    def test_flujo_basico(self):
        s = self._correr(["2", "1", "", "2", "1001", "0"])
        self.assertIn("Primero debe cargar", s)
        self.assertIn("[1001] Juan Pérez", s)

    def test_falla_de_carga_conserva_datos_previos(self):
        s = self._correr(["1", "", "1", "no_existe.csv", "2", "1001", "0"])
        self.assertIn("No se pudo leer", s)
        self.assertIn("[1001] Juan Pérez", s)


if __name__ == "__main__":
    unittest.main()
