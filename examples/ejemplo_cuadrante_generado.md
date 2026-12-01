# Ejemplo de cuadrante generado

Este es el resultado completo al cruzar [`plantilla_empleados.csv`](plantilla_empleados.csv) con [`prevision_demanda_semana.csv`](prevision_demanda_semana.csv). Sigue las reglas y el formato del [prompt maestro](../agent/SYSTEM_PROMPT.md). Todos los nombres y datos son ficticios.

> **Cómo se ha obtenido.** Es un ejemplo de referencia preparado con Claude. El reparto de turnos se calculó con un optimizador matemático, que no forma parte del repositorio. Después se revisó con [`validar_cuadrante.py`](../scripts/validar_cuadrante.py). No es la transcripción literal de un chat: cada IA puede proponer otro reparto, más o menos acertado, y cometer errores. Por eso conviene validar siempre el resultado.
>
> El optimizador confirmó que, con estos datos, turnos y reglas, **no se puede bajar de 1 puesto sin cubrir**. Con ese hueco y las horas exactas, tampoco se puede trabajar en menos de **4 días libres preferidos**.

El mismo cuadrante está disponible en [`cuadrante_generado.csv`](cuadrante_generado.csv), listo para el validador.

---

### 1) Cuadrante semanal

| Empleado | Puesto | Lunes | Martes | Miércoles | Jueves | Viernes | Sábado | Domingo |
|---|---|---|---|---|---|---|---|---|
| Lucía Romero | Sala | L | L | P 12:00–16:00 / 20:00–00:00 | P 12:00–16:00 / 20:00–00:00 | P 12:00–16:00 / 20:00–00:00 | P 12:00–16:00 / 20:00–00:00 | P 12:00–16:00 / 20:00–00:00 |
| Marcos Vidal | Sala | P 12:00–16:00 / 20:00–00:00 | P 12:00–16:00 / 20:00–00:00 | L | L | P 12:00–16:00 / 20:00–00:00 | P 12:00–16:00 / 20:00–00:00 | P 12:00–16:00 / 20:00–00:00 |
| Nerea Santos | Sala | L | L | CL 12:00–18:00 | A 10:00–18:00 | N 20:00–00:00 | P 12:00–16:00 / 20:00–00:00 | C 12:00–16:00 |
| Adrián Costa | Sala | L | L | L | N 20:00–00:00 | N 20:00–00:00 | P 12:00–16:00 / 20:00–00:00 | C 12:00–16:00 |
| Paula Ferrer | Sala | A 10:00–18:00 | C 12:00–16:00 | L | L | N 20:00–00:00 | L | C 12:00–16:00 |
| Hugo Navarro | Barra | L | L | P 12:00–16:00 / 20:00–00:00 | P 12:00–16:00 / 20:00–00:00 | P 12:00–16:00 / 20:00–00:00 | P 12:00–16:00 / 20:00–00:00 | P 12:00–16:00 / 20:00–00:00 |
| Carla Méndez | Barra | P 12:00–16:00 / 20:00–00:00 | P 12:00–16:00 / 20:00–00:00 | L | L | N 20:00–00:00 | NL 18:00–00:00 | C 12:00–16:00 |
| Andrés Molina | Cocina | L | L | P 12:00–16:00 / 20:00–00:00 | P 12:00–16:00 / 20:00–00:00 | P 12:00–16:00 / 20:00–00:00 | P 12:00–16:00 / 20:00–00:00 | P 12:00–16:00 / 20:00–00:00 |
| Fátima Alaoui | Cocina | A 10:00–18:00 | A 10:00–18:00 | T 16:00–00:00 | L | L | T 16:00–00:00 | T 16:00–00:00 |
| Diego Herrera | Cocina | P 12:00–16:00 / 20:00–00:00 | P 12:00–16:00 / 20:00–00:00 | L | L | P 12:00–16:00 / 20:00–00:00 | P 12:00–16:00 / 20:00–00:00 | P 12:00–16:00 / 20:00–00:00 |
| Rosa Jiménez | Cocina | L | L | CL 12:00–18:00 | A 10:00–18:00 | A 10:00–18:00 | L | A 10:00–18:00 |
| Iván Pardo | Cocina | L | L | L | N 20:00–00:00 | N 20:00–00:00 | P 12:00–16:00 / 20:00–00:00 | C 12:00–16:00 |

### 2) Auditoría de horas

| Empleado | Horas contrato | Horas asignadas | Diferencia | Días libres | Estado |
|---|---|---|---|---|---|
| Lucía Romero | 40 | 40 | 0 | 2 (lunes y martes) | ✅ Correcto |
| Marcos Vidal | 40 | 40 | 0 | 2 (miércoles y jueves) | ✅ Correcto |
| Nerea Santos | 30 | 30 | 0 | 2 (lunes y martes) | ✅ Correcto |
| Adrián Costa | 20 | 20 | 0 | 3 (lunes, martes y miércoles) | ✅ Correcto |
| Paula Ferrer | 20 | 20 | 0 | 3 (miércoles, jueves y sábado) | ✅ Correcto |
| Hugo Navarro | 40 | 40 | 0 | 2 (lunes y martes) | ✅ Correcto |
| Carla Méndez | 30 | 30 | 0 | 2 (miércoles y jueves) | ✅ Correcto |
| Andrés Molina | 40 | 40 | 0 | 2 (lunes y martes) | ✅ Correcto |
| Fátima Alaoui | 40 | 40 | 0 | 2 (jueves y viernes) | ✅ Correcto |
| Diego Herrera | 40 | 40 | 0 | 2 (miércoles y jueves) | ✅ Correcto |
| Rosa Jiménez | 30 | 30 | 0 | 3 (lunes, martes y sábado) | ✅ Correcto |
| Iván Pardo | 20 | 20 | 0 | 3 (lunes, martes y miércoles) | ✅ Correcto |
| **TOTAL** | **390** | **390** | **0** | | |

### 3) Alertas operativas

- 🔴 **Crítica: sábado, cena (demanda Alta), Sala. Hay 4 personas, se necesitan 5 y falta 1.**
  - **Causa:** entre Sala y Barra se necesitan 7 personas (5 + 2) y solo hay 6 disponibles: Lucía, Marcos, Nerea, Adrián, Hugo y Carla. Paula no está disponible los sábados y nadie de Cocina puede apoyar en Sala. Las 6 personas ya trabajan toda la cena, así que ampliar sus horas no resolvería el hueco.
  - **Opción 1:** contratar un refuerzo externo de Sala de 20:00 a 00:00. Antes, revisa con tu asesoría el tipo de contrato y el alta.
  - **Opción 2:** no aceptar más reservas (ya hay 104) y escalonar las llegadas. Esto reduce la presión, pero no cubre el puesto. Si cambia la previsión, actualiza el mínimo de Sala y pide un nuevo cuadrante.
- 🟡 **Informativa: 4 días libres preferidos no concedidos.** Se ha dado prioridad a las horas exactas y a la cobertura mínima. A cada una de estas personas se le concede uno de los dos días que pidió:
  - **Marcos:** trabaja el martes y libra el miércoles.
  - **Fátima:** trabaja el miércoles y libra el jueves.
  - **Diego:** trabaja el martes y libra el miércoles.
  - **Rosa:** trabaja el domingo y libra el sábado.

Pendiente de revisar: descanso entre el domingo anterior y este lunes.

---

## Comprobación con el validador

Desde la carpeta raíz del repositorio:

```text
python scripts/validar_cuadrante.py --empleados examples/plantilla_empleados.csv --turnos examples/cuadrante_generado.csv --demanda examples/prevision_demanda_semana.csv
```

El resultado es **VÁLIDO, con 0 errores y 5 avisos**: el hueco del sábado y los cuatro días preferidos no concedidos. Los avisos no invalidan el cuadrante, pero requieren la decisión de una persona. Si prefieres que también lo invaliden, añade `--estricto`.

El script no interpreta la disponibilidad escrita en texto libre. En este ejemplo, esas restricciones se incluyeron en el optimizador.
