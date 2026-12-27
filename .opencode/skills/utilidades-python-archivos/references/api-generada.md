<!-- GENERADO por scripts/skills_sync.py. No editar a mano. -->
# API generada — `utilidades-python-archivos`

Contrato extraído del código actual. La semántica, límites y ejemplos viven en `SKILL.md` y las referencias manuales.

## `csv_writer` (1.0.0)

- Archivo: `utils/csv_writer.py`
- Self-check: `python -m utils.csv_writer`

### Símbolos públicos
- `class CSVWriter`
  - `write_data(self, data: List[Any], mode: str = 'w') -> None`
  - `add_row(self, row: List[Any]) -> None`
  - `is_empty_csv(self) -> bool`
  - `clear_file(self) -> None`
  - `read_all(self) -> List[Dict[str, Any]]`
- `exportar_csv(filename: str, datos: List[Any], cabecera: Optional[List[str]] = None, modo: str = 'sobrescribir') -> bool`

### Dependencias
- Internas: ninguna
- Externas: ninguna

## `json_writer` (1.0.1)

- Archivo: `utils/json_writer.py`
- Self-check: `python -m utils.json_writer`

### Símbolos públicos
- `class JsonFileWriter`
  - `write(self, data: Any) -> None`
  - `read(self) -> Any`
  - `append(self, data: Union[list, dict]) -> None`

### Dependencias
- Internas: ninguna
- Externas: ninguna

## `text_writer` (1.0.1)

- Archivo: `utils/text_writer.py`
- Self-check: `python -m utils.text_writer`

### Símbolos públicos
- `class TextFileWriter`
  - `write_data(self, data: str, mode: str = 'w') -> None`
  - `add_line(self, line: str) -> None`
  - `clear_file(self) -> None`
  - `read_all(self) -> str`

### Dependencias
- Internas: ninguna
- Externas: ninguna
