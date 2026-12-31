<!-- GENERADO por scripts/skills_sync.py. No editar a mano. -->
# API generada — `utilidades-python-mantenimiento`

Contrato extraído del código actual. La semántica, límites y ejemplos viven en `SKILL.md` y las referencias manuales.

## `check_updates` (1.0.0)

- Archivo: `utils/check_updates.py`
- Self-check: `python -m utils.check_updates`

### Símbolos públicos
- `VERSION_RE = re.compile('__version__\\s*=\\s*["\\\']([\\d.]+)["\\\']')`
- `parse_version(v: str) -> Tuple[int, ...]`
- `extract_version(filepath: str) -> Optional[str]`
- `find_utilities(source_dir: str) -> Dict[str, str]`
- `compare(source_dir: str, dest_dir: str) -> List[Tuple[str, str, str, str]]`
- `print_report(source_dir: str, dest_dir: str, rows: List[Tuple[str, str, str, str]]) -> int`
- `main(argv: List[str]) -> int`
- `self_check() -> None`

### Dependencias
- Internas: ninguna
- Externas: ninguna

## `extensiones/check_updates.py` (1.1.0)

- Archivo: `extensiones/check_updates.py`
- Self-check: `python extensiones/check_updates.py`

### Símbolos públicos
- `VERSION_RE = re.compile('__version__\\s*=\\s*["\\\']([\\d.]+)["\\\']')`
- `parse_version(v: str) -> Tuple[int, ...]`
- `extract_version(filepath: str) -> Optional[str]`
- `VERSION_FILES = ('Dockerfile', 'scanner.py')`
- `find_extensions(parent_dir: str) -> Dict[str, str]`
- `compare(source_dir: str, dest_dir: str) -> List[Tuple[str, str, str, str]]`
- `print_report(source_dir: str, dest_dir: str, rows: List[Tuple[str, str, str, str]]) -> int`
- `main(argv: List[str]) -> int`
- `self_check() -> None`

### Dependencias
- Internas: ninguna
- Externas: ninguna

## `scripts/validar.sh` (sin versión)

- Archivo: `scripts/validar.sh`
- Self-check: no

### Dependencias
- Internas: ninguna
- Externas: ninguna
