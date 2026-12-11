# Sistema de gestión de clientes (CSV)

Implementación en **Python 3.8+** (solo librería estándar, sin instalar nada) del diseño
representado en `diagramas/` (diagrama de clases y diagrama de secuencia).

## Ejecutar

```bash
python main.py            # menú interactivo (usa clientes.csv)
python main.py --csv ruta.csv
python main.py --demo     # recorrido automático para la demostración
python -m unittest discover -s tests -v   # pruebas
```

## Funcionalidades (requerimientos RF)

| RF | Opción del menú | Clase / método |
|----|-----------------|----------------|
| 1. Carga desde CSV | 1 | `CargadorCSV.cargar()` |
| 2. Búsqueda por ID | 2 | `GestorClientes.buscar_por_id()` |
| 3. Listado por ciudad | 3 | `GestorClientes.listar_por_ciudad()` |
| 4. Listado por edad (menor a mayor) | 4 | `GestorClientes.listar_por_edad()` |
| Reporte de inválidos | 5 | `ResultadoCarga.errores` |

## Reglas de validación (`ValidadorCliente`)

- ID: entero positivo y único.
- Nombre y email obligatorios; email con formato válido.
- Ciudad obligatoria; se normaliza (`manta` → `Manta`) y la búsqueda ignora mayúsculas y tildes.
- Edad: entero entre 0 y 120.
- Línea incompleta o con columna extra con datos → inválida.

Los registros inválidos **no detienen la carga**: se ignoran y se reportan (línea, contenido y motivo).
Con el `clientes.csv` entregado: 1000 líneas → **939 válidos, 61 inválidos**.

## Restricciones cumplidas

Consola, sin persistencia (nada se guarda), sin servidores externos, autónomo y local.
Búsqueda por ID en O(1) (diccionario) y por ciudad con índice; el orden por edad se calcula una vez y se reutiliza.

## Estructura

```
main.py                    punto de entrada
clientes.csv               datos
sistema_clientes/          cliente, errores, resultado_carga, validador_cliente,
                           cargador_csv, gestor_clientes, menu_consola
tests/test_sistema.py      12 pruebas automáticas
diagramas/                 .drawio (editables) y PDF
```
