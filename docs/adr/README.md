# Registro de decisiones (ADR)

Decisiones significativas del proyecto en formato ligero: contexto, opciones,
decisión y consecuencias. Los ADR aceptados no se reescriben; si cambia una
decisión se crea otro ADR que la sustituya.

| ID | Título | Estado | Fecha |
|---|---|---|---|
| [ADR-0001](0001-escaner-vulnerabilidades-host.md) | `check_vulnerabilidades` en host sin socket de Docker | Aceptada | 2026-12-31 |
| [ADR-0002](0002-utils-copiables-solo-stdlib.md) | `utils/` copiables archivo a archivo y solo stdlib | Aceptada | 2026-12-31 |
| [ADR-0003](0003-escritura-atomica-json-writer.md) | Escritura atómica en `json_writer` | Aceptada | 2026-12-31 |
| [ADR-0004](0004-enviar-notificaciones-uid-gid.md) | `enviar_notificaciones` con uid/gid del host en ejecución | Aceptada | 2026-12-31 |
| [ADR-0005](0005-skills-canonico-opencode.md) | Skills canónicas en `.opencode/skills` con sincronización local | Aceptada | 2026-12-31 |
| [ADR-0006](0006-puerta-calidad-sast.md) | Puerta de calidad con lint, tests, secretos, dependencias y SAST | Aceptada | 2026-12-31 |

Las fechas indican el día de registro de la decisión vigente en este
repositorio; alguna se tomó antes y se documenta aquí al cerrar `L2-03`.
