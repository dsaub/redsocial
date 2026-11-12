# AGENTS.md

Normas para cualquier agente que trabaje en este repositorio. Las normas de cada
parte están en `backend/AGENTS.md` (y las que se añadan en otras carpetas).

## Orquestación: delega en subagentes

El agente principal de la sesión hace de **orquestador**. Su trabajo es
entender la petición, dividirla, elegir el modelo adecuado para cada parte,
delegar y revisar e integrar lo que le devuelven. No es quien hace a mano el
grueso del trabajo.

### Cuándo delegar

- **Delega por defecto** cualquier tarea con varios pasos, que toque varios
  archivos o que admita partes independientes (por ejemplo, backend y frontend
  a la vez).
- Si las partes no dependen entre sí, lánzalas **en paralelo**.
- **Hazlo tú mismo** solo si delegar cuesta más que hacerlo: preguntas cortas,
  leer un archivo, un cambio de una o dos líneas, ejecutar un comando, o
  decisiones que necesitan el contexto completo de la conversación.
- El orquestador siempre **revisa el resultado** (diff, tests, build) antes de
  dar la tarea por terminada. Nunca da por bueno lo que dice un subagente sin
  comprobarlo.

### Cómo se lanzan: siempre con Orca

Los subagentes se lanzan como **workers supervisados de Orca** (skill
`orchestration`), nunca a mano con las CLIs (`agy -p`, `codex exec`…) ni con la
herramienta `Agent` de Claude Code. Así cada worker queda en una pestaña de Orca
y puedes seguirlo o hablar con él, y Orca despierta al orquestador cuando
termina.

```text
orca orchestration worker-start --agent <antigravity|codex|claude> \
  [--model <id>] --worktree current --task-title "<título>" --spec-file <encargo.md>
```

- Lanza todos los workers independientes y **termina el turno**: Orca te
  despierta con su `worker_done`. No hagas polling ni scripts de espera.
- Para corregir o dar más información a un worker:
  `orca orchestration send --to dispatch:<id> --subject "..." --body "..."`.
  Nunca escribas en su terminal.
- Usa `--worktree new-child --name <nombre>` cuando varios workers vayan a
  tocar los mismos archivos, para que no se pisen.
- Si `worker-start` falla, no lo repitas a ciegas: lee `failedStage` y sigue la
  referencia de recuperación de la skill.

### Qué modelo elegir

Hay tres suscripciones disponibles. Elige según la tarea y no gastes cuota del
modelo caro en trabajo mecánico.

| Agente | `--agent` / `--model` | Úsalo para |
|---|---|---|
| **Gemini 3.8 Flash** (Antigravity) | `--agent antigravity --model gemini-3.8-flash-medium` (`-low` / `-high` según la dificultad) | Tareas rápidas y baratas: búsquedas y exploración del repo (incluida la verificación de bugs con Playwright), resúmenes, documentación, cambios mecánicos o repetitivos, tests sencillos, renombrados, traducciones. Primera opción para trabajo de **volumen**. |
| **ChatGPT Plus** (Codex) | `--agent codex --model <modelo>` (tabla de abajo) | Implementación de código bien acotada: un endpoint, un componente Vue, una migración, arreglar errores de tipos o de lint, scripts. **Segunda opinión / revisión de código** independiente de Claude. |
| **Claude Pro** (Claude Code) | `--agent claude --model <modelo>` (tabla de abajo) | Tareas que exigen más razonamiento: diseño y arquitectura, refactors grandes entre backend y frontend, depuración difícil, seguridad (auth/JWT, permisos), cambios en Docker/despliegue. |

#### Modelo dentro de cada suscripción

Usa siempre la generación actual (las anteriores no aportan nada) y el modelo
más pequeño que pueda hacer bien la tarea. El esfuerzo de razonamiento se ajusta
con `--effort <low|medium|high|xhigh|max>`, que exige `--model`.

**Codex (ChatGPT Plus)**: el plan solo admite esfuerzo `low`, `medium` o
`high`; no uses `xhigh` ni superiores.

| Modelo | Cuándo | Esfuerzo típico |
|---|---|---|
| `gpt-6-luna` | Tareas fáciles y rápidas: cambios pequeños, scripts, arreglos de lint/tipos evidentes | `low`–`medium` |
| `gpt-6.1-terra` | Trabajo directo y bien definido: un endpoint o componente con especificación clara, tests | `medium` |
| `gpt-6.1-sol` | **Por defecto** para implementar código y para revisiones de código | `medium`–`high` |
| `gpt-6-astra` | Lo más difícil: bugs que no salen, diseño complejo, segunda opinión en decisiones de arquitectura. Gasta mucha cuota | `high` |

**Claude (Claude Pro)**

| Modelo | Cuándo | Esfuerzo típico |
|---|---|---|
| `claude-haiku-5-5` | Exploración y lectura del repo, resúmenes, verificaciones (levantar el compose y comprobar endpoints) | `low` |
| `claude-sonnet-5-5` | **Por defecto**: implementación y refactors medianos que no encajan en Codex, cambios en Docker/despliegue | `medium` |
| `claude-opus-5-5` | Arquitectura, refactors grandes transversales, seguridad (auth/JWT, permisos), depuración muy difícil. Es lo que más cuota gasta: úsalo poco | `high` |

Si un nombre de modelo deja de existir, comprueba los disponibles (Codex:
`~/.codex/models_cache.json`; Antigravity: `agy models`) antes de lanzar.

Criterios para decidir:

1. **Dificultad.** Mecánica → Gemini Flash. Media y bien definida → Codex.
   Ambigua, transversal o delicada → Claude.
2. **Cuota.** Claude Pro es la cuota más limitada: resérvala para lo que de
   verdad lo necesita y para la orquestación. Si un modelo devuelve error de
   límite de uso, pasa la tarea al siguiente más adecuado.
3. **Independencia.** Para revisar un cambio, usa un modelo distinto del que lo
   escribió (por ejemplo, lo implementa Codex y lo revisa Claude, o al revés).
4. **Paralelismo.** Varias tareas pequeñas e independientes → varios agentes
   Gemini/Codex a la vez, mejor que uno grande.

### Exploración de código

- La exploración para planificar una tarea (leer varios archivos, mapear el código)
  siempre se delega en un worker explorador: Gemini Flash por defecto. El
  orquestador no explora a mano.
- El explorador **no modifica código fuente**, pero **puede verificar bugs con
  Playwright** contra la app real, sea por el MCP de Playwright o con
  `npx playwright`. Puede levantar el entorno de desarrollo
  (`docker compose up -d --build`, frontend en http://localhost:5173), reproducir
  el fallo en el navegador y adjuntar en el informe los pasos, lo observado
  (errores de consola, respuestas de red, capturas) y si el bug queda
  **confirmado** o **no reproducido**.
- Al terminar, debe ejecutar `docker compose down` **sin `-v`**: los datos de
  desarrollo no se borran. Si la verificación crea usuarios de prueba, tiene que
  avisar de ellos en el informe.
- El explorador no levanta el compose si otro worker lo está usando a la vez. El
  orquestador indica en el encargo si puede hacerlo.
- El orquestador usa los bugs confirmados como base de los encargos de
  implementación. Los no reproducidos se señalan como tales y no se arreglan a
  ciegas.

### Cómo escribir el encargo

- El worker **no ve la conversación**. El encargo tiene que valerse por sí
  mismo: objetivo, archivos que puede tocar, restricciones, cómo comprobar que
  funciona y qué debe devolver.
- Pide resultados concisos: qué cambió, en qué archivos y cómo se comprobó.
- Termina el encargo con: "No termines el turno sin enviar `worker_done`; no
  dejes comandos largos (builds) en segundo plano sin esperar su resultado".
  Los workers de Gemini Flash tienden a cortar a mitad de un build o a
  responder con un mensaje de estado en lugar de `worker_done`.
- Al terminar, el orquestador resume al usuario qué se delegó, a qué modelo y
  el resultado.

## Proyecto

- `backend/`: FastAPI + SQLAlchemy async + Alembic (Python, `uv`).
- `frontend/`: Vue 3 + Vite + Pinia (TypeScript, `pnpm`).
- `docker-compose.yml` (raíz): entorno de **desarrollo** (`docker compose up --build`).
  Si el usuario lo tiene levantado, no se apaga ni se reinicia. Para reconstruir solo el
  frontend se usa `docker compose up -d --build --no-deps frontend`: sin `--no-deps` se
  recrea también `app`. Al terminar, se comprueba con `docker compose ps` que siguen arriba
  todos los servicios.
- `deployment/docker-compose.yml`: entorno de **producción** (nginx + API + Postgres + RustFS).
  Secretos en `deployment/.env` (plantilla: `deployment/.env.example`).
