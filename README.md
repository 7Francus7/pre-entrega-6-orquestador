# Pre-entrega 6 · Orquestador multiagente con LangGraph

[Ver la demo ejecutada](demo.ipynb) · [Grafo](graph.py) · [Pruebas](test_graph.py)

¿Cuánto variaron las ventas entre enero de 2025 y enero de 2026? El investigador encuentra 1200 unidades en el registro actual. El supervisor detecta que falta el primer mes y pide buscarlo en el archivo. Con las 800 unidades recuperadas, el analista obtiene un aumento de **400 unidades (+50 %)**.

El prototipo compara ventas mensuales mediante agentes basados en reglas. Usa datos ficticios de [ventas.sql](data/ventas.sql) cargados en SQLite en memoria. Funciona sin LLM, claves ni conexión a internet después de instalar las dependencias.

## Ejecución

Con Python 3.11 desde la raíz del repositorio, creá el entorno y activalo.

```bash
python -m venv .venv
# PowerShell
.\.venv\Scripts\Activate.ps1
# Linux o macOS
# source .venv/bin/activate
```

```bash
python -m pip install -r requirements.txt
python graph.py
python graph.py "Compará ventas de 2026-02 y 2026-03"
python -m unittest -v
```

Incluí la palabra **ventas** y dos meses distintos en formato **AAAA-MM**. El primero es la base. Hay datos de enero a marzo de 2025 y 2026. La operación siempre es la comparación absoluta y porcentual. Si la base es cero, se informa la diferencia y se deja el porcentaje indefinido.

Para repetir la demo, instalá `python -m pip install ipykernel`, abrí `demo.ipynb` en VS Code con la extensión Jupyter y elegí el kernel de `.venv`. Las salidas guardadas muestran la ruta directa, la búsqueda en archivo, el cierre por datos insuficientes y la corrección de un cálculo erróneo.

## Topología jerárquica

```mermaid
flowchart TD
    I([Inicio]) --> S{Supervisor}
    S -->|Buscar meses pendientes| R[Investigador]
    S -->|Calcular o corregir| A[Analista]
    R --> V[Validation]
    A --> V
    V --> S
    S -->|Resultado aprobado o cierre incompleto| F[Síntesis]
    F --> E([Fin])
```

El análisis depende de que existan dos registros válidos. Centralizar la decisión en el supervisor permite pedir una corrección al especialista responsable sin repetir el trabajo aprobado. La función `route` limita los destinos con `Literal`.

- **Investigador** recibe los meses pendientes y la fuente. Ejecuta `search_sales` en otro hilo para evitar bloquear el bucle asíncrono.
- **Analista** recibe los meses ordenados y la evidencia validada. Su herramienta `compare` calcula la diferencia y la variación relativa redondeada a dos decimales.
- **Validation** admite solo meses pendientes, fuente solicitada y unidades enteras no negativas. Preserva el primer registro aprobado. Recalcula ambas métricas y devuelve cualquier discrepancia al supervisor.
- **Supervisor** consulta el archivo una sola vez si faltan registros. Puede pedir un nuevo cálculo ante un conflicto. Tras cuatro delegaciones como máximo, cierra el flujo.
- **Síntesis** muestra fuentes, cifras y variación únicamente si `task_completed` es verdadero. En caso contrario explica el motivo del cierre.

### Decisiones del supervisor

| Condición | Próximo nodo | Acción |
| --- | --- | --- |
| Consulta válida | Investigador | Buscar ambos meses en el registro actual |
| Falta un mes o ambos | Investigador | Consultar solo los pendientes en el archivo |
| Evidencia completa | Analista | Calcular variaciones |
| Cálculo inválido y quedan pasos | Analista | Descartar el resultado y recalcular |
| Cálculo aprobado | Síntesis | Informar unidades, fuentes y porcentaje |
| Entrada inválida, fuentes agotadas o límite sin aprobación | Síntesis | Explicar por qué no se pudo completar |

Ambos especialistas usan herramientas de LangChain registradas con `@tool`. [search_sales](agents/research_agent.py) recibe una lista de meses y una fuente mediante `ainvoke`. [compare](agents/analyst_agent.py) recibe solo dos cantidades mediante `invoke`.

La cuarta sección de la [demo](demo.ipynb) muestra cada nodo con `graph.astream`. Para ventas de 1200 a 1500 unidades, se inyecta un 99 % incorrecto en el primer intento. El supervisor vuelve a delegar el cálculo y la herramienta obtiene el 25 % correcto. La búsqueda se ejecuta una sola vez.

## Estado y pruebas

[State](state.py) extiende `MessagesState`. Los mensajes con autor conservan la traza. Cada especialista tiene un esquema de entrada acotado y devuelve actualizaciones parciales. El lote provisional (`batch`) se valida antes de incorporarse a `evidence`. El grafo solo admite mensajes como entrada externa. Así se evita que una consulta sobrescriba el contador o marque la tarea como completada. Cada llamada a `graph.ainvoke` tiene su propio estado.

Las pruebas cubren recuperación desde el archivo, consultas concurrentes con caída y base cero, datos ausentes, entradas inválidas, corrección de un cálculo y corte ante errores persistentes. También se prueban resultados incompletos, conflictos entre fuentes y campos internos enviados por el usuario.
