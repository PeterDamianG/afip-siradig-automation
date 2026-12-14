---
name: pagosafip-revision-final
description: "Última validación humana y envío del formulario SiRADIG. Genera el informe (solo lectura), mide el tope de carga directa, pide aprobación con el total exacto y envía por navegador sólo si el total coincide. Incluye el procedimiento para destrabar el tope quitando comprobantes con aprobación exacta. Nunca enviar sin aprobación explícita con el total. Usar cuando el usuario pide revisar, aprobar o enviar el formulario, o cuando la Vista Previa queda bloqueada por tope."
---

## Regla principal

**Nunca enviar sin una aprobación explícita del usuario en el mismo turno, con el total exacto y cada marca de revisión confirmada.** El envío no tiene vuelta atrás. Cada envío genera una presentación nueva (Original la primera vez, después Rectificativa N).

## Pasos

1. Conciliar: `./.venv/bin/python scripts/pipeline.py conciliar`. Debe dar 0 faltantes y 0 montos distintos.
   Si hay `ALQUILER/`, correr también `./.venv/bin/python scripts/alquiler_verificar.py`.
2. Informe: `./.venv/bin/python scripts/pipeline.py revision`. Escribe `output/revision_final.md`. Sólo lectura.
3. Medir tope: `./.venv/bin/python scripts/tope_medir.py`. Si dice BLOQUEADO, no seguir: informar y ofrecer el trámite "Consulta carga no automática" o quitar comprobantes con aprobación.
   - Si el usuario elige quitar, listar los comprobantes exactos (proveedor, mes, factura, monto), calcular el total resultante y pedir aprobación **antes** de tocar el borrador. No quitar el comprobante de mayor monto ni las facturas nuevas sin una instrucción explícita. Preferir gastos completos de un solo comprobante. Después de quitar, medir otra vez la Vista Previa y volver a los pasos 1 a 4 con el nuevo total.
4. Mostrar al usuario: total de la Vista Previa, cruce (cargado por la automatización + preexistente), marcas, el tope medido y, si hay bloqueo, cuánto habría que quitar para volver al último monto aceptado.
5. Pedir aprobación. No enviar en este paso.

## Qué mostrar

- Total con centavos, cantidad de comprobantes cargados por la automatización, y los 4 preexistentes.
- Marcas: montos individuales altos (> 1.000.000), comprobantes leídos visualmente (con su `_origen`), excluidos (con motivo), preexistentes.
- Lo que NO está en el envío (por ejemplo, un comprobante quitado por tope), con su número y monto.
- Estado del tope.

## Aprobación

- La aprobación nombra el total exacto y confirma las marcas. Ejemplo: "Acepto enviar por $ 1.234.567,89, con los comprobantes quitados, y confirmo las marcas".
- Un "ok" general no alcanza si hay marcas abiertas. Pedir confirmación de cada una.
- Si el usuario cambia el total (por ejemplo, al quitar comprobantes), volver a los pasos 1 a 4 y pedir una **nueva** aprobación con el total resultante. La aprobación del total anterior no sirve para el nuevo.

## Guardia de duplicados

Si el total de la Vista Previa es igual al `ultimo_envio.total` de `output/envio.json` y no hay meses ni comprobantes nuevos, **no enviar**. Informar “sin cambios” y no generar una rectificativa idéntica. El script de envío ya lo bloquea; para forzar un reenvío excepcional, `FORZAR_ENVIO=1`.

## Envío (sólo tras aprobación)

Comando:

```
./.venv/bin/python scripts/pipeline.py enviar <total aprobado, ej: 1.234.567,89>
```

El paso hace, en orden:
1. Mide el tope. Si está bloqueado, no envía.
2. Abre la Vista Previa por navegador y compara el total con el aprobado. Si no coincide, aborta sin hacer clic.
3. Hace clic en "Enviar al Empleador…", y después en "Generar Presentación".
4. Registra el evento en `output/logs/`.

Después del envío:
- Verificar la confirmación en pantalla ("Presentación generada y puesta a disposición de su empleador").
- Verificar el número de presentación en `scripts/siradig_revisar_enviados.py` (navegador; el listado por HTTP viene vacío).
- Actualizar `output/envio.json` **a mano**: el pipeline no lo hace solo. Guardar número de presentación, descripción, fecha, total, `incluye` (equipamiento + alquiler) y los comprobantes excluidos/quitados con su monto.
- Si hay alquiler, ejecutar `alquiler_marcar_enviado.py --presentacion <N> --fecha <dd/mm/aaaa>` y agregar la presentación a `output/alquiler/control.json`.
- El envío final usa Chromium. Si falta, `playwright install chromium`; el preflight lo detecta.

## Resultado histórico

- El proyecto ya envió presentaciones originales y rectificativas en pruebas reales. Este repositorio público no incluye números, fechas ni importes de esas presentaciones.

## Alquiler

- El total de la Vista Previa incluye equipamiento + alquiler. No comparar sólo contra equipamiento.
- Los registros de alquiler enviados no son editables: el error “Deducción de Alquiler de Inmuebles inválida o inexistente” significa que ya se enviaron, no que se perdieron.

## Tope

- No hay un límite fijo conocido: **medir siempre** con `scripts/tope_medir.py` antes de enviar. En una prueba real se midió un monto aceptado y otro mayor que AFIP bloqueó; el tope está entre ambos. No asumir un número fijo.
- El tope es del rubro de equipamiento; el alquiler tiene su propio límite del 40%.
- Si bloquea: no enviar. Opciones: (a) Presentación Digital "SIRADIG – Consulta carga no automática" con documentación de respaldo, o (b) quitar comprobantes con aprobación exacta.
- Para quitar, usar el procedimiento de `pagosafip-siradig-http`: listar comprobantes con `codigo`, preferir gastos completos de un solo comprobante, verificar antes de borrar y medir después. No quitar el comprobante de mayor monto ni las facturas nuevas sin instrucción explícita.
- Sólo medir cuando el usuario lo pida o antes de enviar.
