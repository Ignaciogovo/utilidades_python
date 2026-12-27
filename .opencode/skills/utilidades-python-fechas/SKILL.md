---
name: Utilidades Python - Fechas
description: Convertir y validar fechas con time_utils, formato compacto YYYYMMDD y extendido YYYY-MM-DD. Usar antes de escribir parsers de fechas propios o ante dudas sobre qué formato acepta cada función.
---

# Fechas

Usa `time_utils` para convertir entre `date` y el formato compacto `YYYYMMDD`, y para validar fechas.

## Formatos

- `convert_str_en_fecha` y `convert_fecha_en_str` usan el formato **compacto** `YYYYMMDD`.
- `es_fecha_valida` acepta un objeto `date` o un string en formato **extendido** `YYYY-MM-DD`.
- Un string compacto `"20260710"` no es válido para `es_fecha_valida`; conviértelo primero con `convert_str_en_fecha` si quieres validarlo.

## API

```python
from datetime import date
from utils.time_utils import (
    convert_str_en_fecha,
    convert_fecha_en_str,
    es_fecha_valida,
)

fecha = convert_str_en_fecha("20260710")   # date(2026, 7, 10)
texto = convert_fecha_en_str(fecha)        # "20260710"
es_fecha_valida("2026-07-10")              # True
es_fecha_valida("20260710")                # False
```

- `convert_str_en_fecha` lanza `ValueError` si el valor no es un string de 8 caracteres o si la fecha no existe.
- `convert_fecha_en_str` espera un objeto con `strftime`; un `datetime` también funciona porque hereda de `date`.
- `es_fecha_valida` devuelve `False` para `None`, números, strings vacíos, fechas imposibles y strings compactos.

No uses esta utilidad para zonas horarias, horas, formatos localizados ni cálculos de intervalos.
