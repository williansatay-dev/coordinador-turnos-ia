# 🗓️ Contrata a tu Coordinador de Turnos con IA gratis

[![Licencia: MIT](https://img.shields.io/badge/Licencia-MIT-green.svg)](LICENSE)

**Prepara el cuadrante semanal de tu restaurante o pyme con la IA que ya usas.** Le das tu plantilla y la previsión de la semana. Te devuelve una propuesta de turnos, la auditoría de horas y las alertas de los puestos que no puede cubrir.

Los archivos son gratuitos y no necesitas saber programar. Puedes usarlos en Claude, ChatGPT o Gemini, con los límites de uso de tu plan.

👉 **[Mira un ejemplo completo](examples/ejemplo_cuadrante_generado.md)** sin instalar ni ejecutar nada.

![Turnos de un sábado en un restaurante ficticio. De 20:00 a 00:00 falta una persona en Sala](assets/vista-previa.png)

## El problema que resuelve

Cuadrar los turnos parece fácil hasta que hay que encajarlo todo a la vez:

| Lo que pasa cada semana | Cómo te ayuda el agente |
|---|---|
| Hay contratos de 40, 30 y 20 horas | Busca las horas exactas de cada persona y avisa de cualquier desviación |
| Alguien cierra a las 00:00 y abre a las 10:00 | Tiene la instrucción de respetar 12 horas de descanso entre jornadas |
| Todos quieren librar los mismos días | Respeta la disponibilidad, intenta conceder los días preferidos y avisa cuando no puede |
| El sábado por la noche falta gente | Te dice en qué puesto, cuántas personas faltan y por qué, para que lo resuelvas antes del servicio |
| Las horas extra aparecen a final de mes | Compara las horas de contrato con las planificadas **antes** de publicar el cuadrante |

El agente planifica. No sustituye el registro de jornada: las horas realmente trabajadas se controlan aparte.

## Así es el resultado

Este es un extracto del [ejemplo completo](examples/ejemplo_cuadrante_generado.md), con un restaurante ficticio de 12 empleados y 390 horas semanales de contrato.

**Cuadrante**

| Empleado | Puesto | Lun | Mar | Mié | Jue | Vie | Sáb | Dom |
|---|---|---|---|---|---|---|---|---|
| Lucía Romero | Sala | L | L | P | P | P | P | P |
| Nerea Santos | Sala | L | L | CL | A | N | P | C |
| Carla Méndez | Barra | P | P | L | L | N | NL | C |
| Fátima Alaoui | Cocina | A | A | T | L | L | T | T |

<sub>**A** 10:00–18:00 · **CL** 12:00–18:00 · **C** 12:00–16:00 · **T** 16:00–00:00 · **NL** 18:00–00:00 · **N** 20:00–00:00 · **P** partido, 12:00–16:00 y 20:00–00:00 · **L** libre. El agente muestra también el horario en cada celda.</sub>

**Auditoría de horas**

| Empleado | Horas contrato | Horas asignadas | Diferencia | Días libres | Estado |
|---|---|---|---|---|---|
| Lucía Romero | 40 | 40 | 0 | 2 (lunes y martes) | ✅ Correcto |
| Nerea Santos | 30 | 30 | 0 | 2 (lunes y martes) | ✅ Correcto |
| Carla Méndez | 30 | 30 | 0 | 2 (miércoles y jueves) | ✅ Correcto |
| Fátima Alaoui | 40 | 40 | 0 | 2 (jueves y viernes) | ✅ Correcto |

**Alertas**

> 🔴 **Sábado, cena, Sala: hay 4 personas, se necesitan 5 y falta 1.** Entre Sala y Barra se necesitan 7 personas y solo hay 6 disponibles. Las 6 ya trabajan toda la cena, así que ampliar sus horas no resolvería el hueco.

El reparto del ejemplo se calculó con un optimizador externo y se revisó con el validador. [Aquí explicamos cómo se hizo](examples/ejemplo_cuadrante_generado.md). Los resultados en tu chat pueden variar.

## 🚀 Inicio Rápido (Sin código - 2 minutos)

1. **Copia el prompt.** Abre [`agent/SYSTEM_PROMPT.md`](agent/SYSTEM_PROMPT.md), pulsa el botón de copiar y pégalo en un chat nuevo de Claude, ChatGPT o Gemini. No lo envíes todavía.
2. **Añade los datos de ejemplo.** Adjunta estos dos archivos. Si tu chat no admite adjuntos, pega su contenido:
   - [`plantilla_empleados.csv`](examples/plantilla_empleados.csv)
   - [`prevision_demanda_semana.csv`](examples/prevision_demanda_semana.csv)
3. **Pide el cuadrante.** Escribe al final del mensaje y envíalo:

   ```text
   Actúa según estas instrucciones y genera el cuadrante de la semana con los dos archivos.
   ```

Si tu plan lo permite, elige un modo de razonamiento. Este tipo de problema exige muchas comprobaciones y los modelos rápidos suelen fallar más.

**Para usarlo cada semana**, guarda el prompt como instrucciones en un Proyecto de Claude, un Proyecto o GPT de ChatGPT, o un Gem de Gemini. Las opciones y los límites de longitud dependen de la herramienta y del plan. Si el prompt no cabe, súbelo como archivo y pide al agente que siga sus instrucciones.

### Adáptalo a tu negocio

1. Descarga los dos CSV, ábrelos con Excel o Google Sheets y cambia los datos. Mantén los nombres de las columnas y guárdalos como CSV UTF-8.
2. Escribe las restricciones con días y horas concretos: «No disponible los sábados» es mejor que «Los sábados le vienen mal».
3. Si una persona pide varios días libres, sepáralos con `|`: `Lunes|Martes`. Son preferencias. Si un día es imposible, indícalo en `disponibilidad_y_restricciones`.
4. Cambia los horarios y las reglas en la sección 2 del prompt. Si cambias los puestos, hazlo en todo el prompt, en la plantilla y en las columnas `min_*` de la demanda.

Cuando ya tengas un cuadrante, puedes usar estas órdenes:

| Escribe | Para |
|---|---|
| `CAMBIO: Diego no puede venir el viernes` | Rehacer el cuadrante con los mínimos cambios posibles |
| `EXPORTAR CSV` | Obtener el archivo para el validador o una hoja de cálculo |
| `CORREGIR: ...` | Corregir los errores que haya encontrado el validador |

## 🖥️ Panel de control

El panel reúne en una pantalla el cuadrante, las horas, la cobertura y las alertas. No hay que instalar nada:

1. Descarga el repositorio desde **Code → Download ZIP** y descomprímelo.
2. Abre [`panel/index.html`](panel/index.html) con doble clic. Verás el restaurante de ejemplo.
3. Pulsa **Empezar con mis datos** y carga la plantilla y la demanda.
4. En la pestaña **Agente**, copia la petición y pégala en el chat donde tengas el prompt. Después pide `EXPORTAR CSV` y pega la respuesta en el panel.
5. Revisa las alertas y pulsa cualquier turno para cambiarlo. Verás cómo afecta a las horas, los descansos y la cobertura **antes de guardarlo**.
6. Aprueba el cuadrante, imprímelo para el equipo y expórtalo a CSV.

- **Las mismas reglas que el validador:** el panel hace las mismas comprobaciones que el script de Python. Puedes cambiar los límites en **Reglas**, y las órdenes que copies para la IA los incluirán.
- **Aprobación:** no se puede aprobar si hay errores o falta la demanda. Cualquier cambio en los turnos, las reglas, los datos o la semana anula la aprobación. Es una ayuda para organizarte, no una firma.
- **Privacidad:** el panel no se conecta a internet ni guarda tus datos. Las órdenes que copias cambian la columna de nombres por códigos, pero **no modifican los textos libres**. Revísalos antes de pegarlos en una IA.
- **Guardado:** al cerrar o recargar la página se pierden los datos. Exporta el cuadrante y conserva tus CSV. La aprobación no se guarda dentro del CSV: solo aparece en el nombre del archivo y en la hoja impresa.
- **Impresión:** la hoja no muestra las horas de contrato, las alertas ni las restricciones. Si no está aprobada, incluye el texto «BORRADOR SIN APROBAR».

## ⚙️ Uso Avanzado (Automatización)

### Valida el cuadrante con Python

Una IA puede equivocarse al sumar o pasar por alto un descanso. [`validar_cuadrante.py`](scripts/validar_cuadrante.py) hace las cuentas **sin IA**. Necesitas Python 3.9 o superior, pero ninguna dependencia.

Descarga el repositorio desde **Code → Download ZIP**, descomprímelo y abre un terminal en su carpeta. Prueba primero el ejemplo:

```bash
python scripts/validar_cuadrante.py --empleados examples/plantilla_empleados.csv --turnos examples/cuadrante_generado.csv --demanda examples/prevision_demanda_semana.csv
```

Según tu sistema, el comando puede ser `python`, `python3` o `py`. El resultado será `VÁLIDO`, con 0 errores y 5 avisos.

Para validar tu propio cuadrante:

1. Escribe `EXPORTAR CSV` en el chat y guarda el resultado como `datos/cuadrante.csv`. Git ignora la carpeta `datos/`, para que no subas datos reales por accidente.
2. Ejecuta el validador con tus archivos.
3. Si hay errores, pégalos en el chat después de `CORREGIR:`. Exporta el nuevo cuadrante y vuelve a validarlo.

| Resultado | Qué revisa |
|---|---|
| **Error** | Horas por encima del contrato, menos de 12 h entre jornadas, más de 9 h de trabajo al día, menos de 2 días libres, turnos solapados y empleados desconocidos |
| **Aviso** | Horas por debajo del contrato, menos de 36 h seguidas de descanso en la semana, días preferidos no concedidos y falta de personal |

- Para revisar también el descanso entre domingo y lunes, añade `--anterior` y el CSV de la semana pasada.
- Los límites se pueden cambiar, por ejemplo con `--descanso-min 11`. Configurar un valor no significa que sea legal en tu caso.
- El CSV puede usar comas o punto y coma, y admite turnos que terminan después de medianoche.
- Todas las opciones se explican al principio del script.

> **El validador no lo comprueba todo.** No interpreta la disponibilidad escrita en texto libre ni comprueba si alguien puede cubrir otro puesto. Tampoco revisa el convenio. `VÁLIDO` significa que no hay errores en las reglas que comprueba, no que el cuadrante cumpla toda la normativa.

### Conéctalo con n8n o Make

El repositorio no incluye un flujo listo para importar. Puedes crearlo con estos pasos:

```mermaid
flowchart LR
    A[Plantilla y demanda] --> B[IA con SYSTEM_PROMPT.md]
    B --> C[IA: EXPORTAR CSV]
    C --> D[validar_cuadrante.py --json]
    D -->|Con errores| E[IA: CORREGIR]
    E --> C
    D -->|Sin errores| F[Revisión del responsable]
    F -->|Aprobado| G[Aviso al equipo]
```

1. **Inicio:** programa el flujo para cada semana o actívalo cuando cambie tu hoja de cálculo.
2. **IA:** usa `SYSTEM_PROMPT.md` como mensaje de sistema y los dos CSV como mensaje de usuario. En la misma conversación, envía después `EXPORTAR CSV`. El uso de una API suele cobrarse aparte de la suscripción al chat.
3. **Validación:** guarda solo el contenido del bloque CSV, sin las marcas de código, y ejecuta el script con `--json`.
4. **Corrección:** si `valido` es `false`, envía los `errores` con `CORREGIR:`, vuelve a exportar y valida. **Limita el proceso a 2 o 3 intentos.** Después, avisa a una persona. Si aparece `error_datos` o no hay un JSON válido, detén el flujo.
5. **Aprobación:** una persona revisa el cuadrante, los avisos y las restricciones antes de enviarlo al equipo.

**En n8n autoalojado** puedes usar el nodo *Execute Command*. Ten en cuenta lo siguiente:

- Desde n8n 2.0 está desactivado por defecto. Consulta la [guía de cambios](https://docs.n8n.io/2-0-breaking-changes) y las implicaciones de seguridad antes de activarlo.
- Python y los archivos deben estar disponibles donde se ejecuta el comando, por ejemplo dentro del contenedor.
- El script termina con código `1` si el cuadrante no es válido y con `2` si no puede leer los datos, y el nodo puede tratarlo como un fallo. En Linux, añade `|| true` al final del comando y decide el siguiente paso según el JSON. Si no hay JSON, detén el flujo.
- Usa rutas fijas. No insertes en el comando textos escritos por usuarios o generados por la IA.

**En Make o n8n Cloud**, ejecuta el validador en un servidor o una función propia. Protege el acceso y conéctalo mediante HTTP. Tendrás que crear esa conexión, porque el repositorio no incluye una API.

## Estructura del repositorio

```text
coordinador-turnos-ia/
├── README.md
├── LICENSE
├── .gitignore
├── agent/
│   └── SYSTEM_PROMPT.md                 # Instrucciones del agente
├── assets/
│   ├── linkedin-post.png                # Imagen para redes (1200 × 1350)
│   └── vista-previa.png                 # Vista previa del repositorio (1280 × 640)
├── examples/
│   ├── plantilla_empleados.csv          # 12 empleados ficticios
│   ├── prevision_demanda_semana.csv     # 14 franjas: comida y cena
│   ├── ejemplo_cuadrante_generado.md    # Resultado completo
│   └── cuadrante_generado.csv           # El mismo cuadrante, para el validador
├── panel/
│   └── index.html                       # Panel de control, sin instalación
└── scripts/
    └── validar_cuadrante.py             # Validador sin dependencias
```

## Antes de usarlo con tu equipo

### Normativa laboral

Las reglas por defecto toman como referencia el [Estatuto de los Trabajadores](https://www.boe.es/buscar/act.php?id=BOE-A-2015-11430) de España. Son un punto de partida, **no asesoramiento legal**:

- **Descanso y jornada:** con carácter general, 12 horas entre jornadas y 9 horas ordinarias al día, salvo que se pacte otra distribución diaria (art. 34.3). Algunos casos tienen reglas especiales.
- **Descanso semanal:** día y medio ininterrumpido, acumulable en periodos de hasta 14 días (art. 37.1). Los 2 días libres por defecto son un criterio de este proyecto. Las 36 horas son una referencia semanal y el script no calcula la acumulación.
- **Tiempo parcial:** con carácter general, no se pueden hacer horas extraordinarias. Las horas complementarias tienen sus propios requisitos (art. 12). La jornada partida también puede tener límites.
- **Pausas:** si la jornada continuada supera las 6 horas, hay que incluir una pausa de al menos 15 minutos (art. 34.4). El ejemplo cuenta las horas completas de cada turno. Comprueba si la pausa es tiempo de trabajo en tu convenio y ajusta los horarios si no lo es.

Revisa también tu convenio, los preavisos, los festivos, el trabajo nocturno y las normas para menores. Si tienes dudas o tu negocio está en otro país, consulta con tu asesoría laboral.

### Protección de datos

- Usa códigos o iniciales en lugar de nombres, siempre que puedas. Aun así, pueden seguir siendo datos personales.
- No escribas el motivo de una restricción, sobre todo si es médico o familiar. «No disponible los martes» es suficiente.
- Antes de usar datos reales, revisa las condiciones de privacidad de la herramienta, si usa tus conversaciones para entrenar modelos y tus obligaciones de protección de datos.
- No subas datos reales a GitHub. `.gitignore` ayuda a evitarlo con las carpetas `datos/` y `privado/` y con los archivos de Excel y CSV, salvo los tres CSV de ejemplo. **No pongas datos reales en esos tres archivos**, porque Git sí los sigue.

### La decisión final es tuya

La IA propone, el validador comprueba una parte y **una persona responsable revisa y aprueba** el cuadrante.

## Licencia

Publicado con [licencia MIT](LICENSE). Puedes usarlo, modificarlo y compartirlo, también con fines comerciales, si conservas el aviso de licencia.
