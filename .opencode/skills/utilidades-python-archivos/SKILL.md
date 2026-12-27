---
name: Utilidades Python - Archivos
description: Leer y escribir CSV, JSON y texto plano con las utilidades reutilizables csv_writer, json_writer y text_writer. Usar antes de crear escritores propios de archivos o ante dudas sobre cabeceras CSV, append JSON o saltos de línea.
---

# Archivos: CSV, JSON y texto

## Elección

| Necesidad | Utilidad | Motivo |
|---|---|---|
| Tabla con columnas y filas | `csv_writer` | Cabeceras, modo sobrescribir/anexar y lectura como lista de dicts |
| Estado o configuración JSON | `json_writer` | Crea carpetas padre y permite `append` de dict o lista |
| Texto plano o log simple | `text_writer` | Append de líneas sin `\n` inicial espurio en archivo nuevo |

No uses estas utilidades para escrituras concurrentes, archivos muy grandes que no quepan en memoria ni para reemplazos atómicos de configuración. En esos casos hace falta lógica adicional del proyecto.

## CSV

```python
from utils.csv_writer import CSVWriter, exportar_csv

ok = exportar_csv("datos/reporte.csv", ["2026-07-10", "42"], cabecera=["fecha", "valor"], modo="sobrescribir")
ok = exportar_csv("datos/reporte.csv", ["2026-07-11", "99"], cabecera=["fecha", "valor"], modo="anexar")

w = CSVWriter("datos/reporte.csv", ["fecha", "valor"])
filas = w.read_all()  # [{"fecha": "...", "valor": "..."}]
```

- `exportar_csv` devuelve `False` si no hay datos o falta la ruta.
- Para anexar a un CSV existente usa `modo="anexar"`. Si el archivo no existe o está vacío, `exportar_csv` escribe cabecera.
- `CSVWriter` no crea carpetas padre. Créalas antes.
- `read_all()` devuelve `[]` si el archivo no existe.

## JSON

```python
from utils.json_writer import JsonFileWriter

w = JsonFileWriter("datos/estado.json")
w.write({"ultima_jornada": 1, "activo": True})
estado = w.read() or {}
w.append({"ultima_jornada": 2})  # update si el JSON existente es dict
```

- `append` hace `update` con dicts y `extend` con listas; lanza `TypeError` si los tipos no coinciden.
- `read()` devuelve `None` si el archivo no existe o está vacío.
- No es atómico ni tiene bloqueo: no lo uses para escrituras concurrentes.
- Un JSON inválido hace que `read()` lance excepción.

## Texto

```python
from utils.text_writer import TextFileWriter

w = TextFileWriter("logs/app.txt")
w.write_data("inicio")
w.add_line("evento 1")
contenido = w.read_all()
```

- `write_data` sobrescribe; `add_line` anexa.
- `add_line` no añade salto final. Si el archivo ya termina en `\n`, puede insertar una línea en blanco.
- No crea carpetas padre.
- `read_all()` devuelve `""` si el archivo no existe.

## Límites y errores habituales

Consulta `references/limites.md` antes de asumir comportamiento atómico, concurrencia, encoding o creación de directorios.
