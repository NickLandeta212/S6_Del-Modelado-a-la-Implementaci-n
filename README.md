# Sistema de gestión de clientes (CSV)

[![Pruebas y demo](https://github.com/NickLandeta212/S6_Del-Modelado-a-la-Implementaci-n/actions/workflows/ci.yml/badge.svg)](https://github.com/NickLandeta212/S6_Del-Modelado-a-la-Implementaci-n/actions/workflows/ci.yml)
[![Abrir en Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/NickLandeta212/S6_Del-Modelado-a-la-Implementaci-n)
[![Ejecutar en Replit](https://replit.com/badge/github/NickLandeta212/S6_Del-Modelado-a-la-Implementaci-n)](https://replit.com/github/NickLandeta212/S6_Del-Modelado-a-la-Implementaci-n)

## Demo web (interfaz gráfica)

**https://nicklandeta212.github.io/S6_Del-Modelado-a-la-Implementaci-n/**

Misma lógica que la versión de consola, con interfaz para celular y computador: cargar el CSV (o usar el de ejemplo), ver cuántos registros fueron válidos o inválidos, buscar por ID, filtrar por ciudad y ordenar por edad. Todo se ejecuta en el navegador; no se guarda nada. Código en `docs/index.html`.

**Otras formas de verlo funcionando:**
- **Demo de consola automática:** pestaña *Actions* → último "Pruebas y demo" → *Summary*.
- **Consola interactiva:** botón *Open in Codespaces*, abrir la terminal y ejecutar `python main.py`.

## Diagramas UML

**Diagrama de clases (estructural)**

![Diagrama de clases](diagramas/diagrama_clases.png)

**Diagrama de secuencia (comportamental)**

![Diagrama de secuencia](diagramas/diagrama_secuencia.png)

Archivos editables en draw.io: `diagramas/*.drawio`.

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
diagramas/                 .drawio (editables), PNG y PDF
docs/                      interfaz web (GitHub Pages): index.html + clientes.csv
```
