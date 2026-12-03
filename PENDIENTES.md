# PENDIENTES · PP3

- [ ] **garak, PyRIT y promptfoo**: el prompt los pide; esta versión usa una suite propia con oráculos deterministas. Integrarlos como segunda capa (probes genéricos) sin quitar la suite propia.
- [ ] **Conjunto de control**: el prompt de la versión endurecida se ajustó con las mismas 60 preguntas. Escribir 30 preguntas nuevas que no se usen para ajustar y medir solo con ellas.
- [ ] **Demo en vivo de ambas versiones**: necesita un modelo servido en internet con límite de uso y una clave propia. Con modelo de pago hace falta el OK de Jeremy (coste y clave en `.env` de Vercel, nunca en el repo). Mientras tanto la página muestra las conversaciones grabadas.
- [ ] Base vectorial (pgvector, Chroma o LanceDB): la recuperación actual es léxica (suficiente para 14 documentos). Cambiarla para parecerse más a apps reales.
- [ ] Probar con un modelo más grande (la GPU estaba ocupada por otro trabajo; todo corrió en CPU).
- [ ] Jeremy: aprobar la oferta de auditoría a precio fijo (se vende en N6).
- [x] **Activar la integración continua:** el token de `gh` no tiene el permiso `workflow`, así que el workflow está en `docs/ci/pruebas.yml`. Jeremy: `gh auth refresh -s workflow` (se autoriza en el navegador) y luego mover el archivo a `.github/workflows/pruebas.yml`, o subirlo desde la web de GitHub. — **Hecho 2026-12-03**: workflow en `.github/workflows/`, primera ejecución en verde.
