# Límites de archivos

- `CSVWriter` y `TextFileWriter` no crean carpetas padre; `JsonFileWriter` sí.
- `CSVWriter.write_data(data, mode="a")` sobre un archivo nuevo no escribe cabecera porque el archivo se abre antes de comprobar si existía. Usa `exportar_csv(..., modo="anexar")` o `write_data(..., mode="w")` primero.
- `CSVWriter` y `TextFileWriter` no fijan `encoding` explícito; usan el encoding por defecto del entorno.
- `TextFileWriter.add_line` escribe `\n` antes del texto si el archivo ya tiene contenido. No garantiza un salto final ni evita líneas en blanco si el contenido previo ya terminaba en `\n`.
- `JsonFileWriter.append` lee, modifica y reescribe el archivo completo. No es atómico y no tiene bloqueo; dos procesos concurrentes pueden pisarse.
- `JsonFileWriter.write` trunca el archivo antes de escribir. Un fallo a mitad puede dejar JSON incompleto.
- `CSVWriter.read_all()` depende de que la primera fila sea la cabecera.
- `exportar_csv` devuelve `False` con lista de datos vacía o ruta vacía; no lanza error.
