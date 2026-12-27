<!-- GENERADO por scripts/skills_sync.py. No editar a mano. -->
# API generada — `utilidades-python-correo`

Contrato extraído del código actual. La semántica, límites y ejemplos viven en `SKILL.md` y las referencias manuales.

## `enviar_correo` (1.0.2)

- Archivo: `utils/enviar_correo.py`
- Self-check: `python -m utils.enviar_correo`

### Símbolos públicos
- `class EmailWriter`
  - `conectar(self) -> None`
  - `enviar(self, asunto: str = None, cuerpo: str = None, html: bool = False) -> None`
  - `cerrar(self) -> None`

### Variables de entorno
- `ASUNTO` — default `'UPS ALERTA'`
- `EMISOR_CORREO` — default `''`
- `PASS_CORREO` — default `''`
- `RECEPTOR_CORREO` — default `''`
- `SMTP_HOST` — default `'smtp.gmail.com'`
- `SMTP_PORT` — default `'587'`
- `TEXTO` — default `''`

### Dependencias
- Internas: ninguna
- Externas: ninguna
