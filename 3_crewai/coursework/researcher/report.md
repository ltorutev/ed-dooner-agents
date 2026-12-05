# Informe: Cómo montaría una fábrica de software autónoma en un VPS de forma eficiente

## 1. Introducción y objetivo del sistema

Montar una fábrica de software autónoma en un VPS es viable, pero solo si se diseña con una mentalidad muy distinta a la de una plataforma monolítica tradicional. El objetivo no debe ser “poner un agente que lo haga todo”, sino construir un sistema operativo de desarrollo que pueda recibir tareas, descomponerlas, ejecutarlas, verificarlas, desplegarlas y aprender de los resultados con el menor consumo posible de recursos.

La clave está en **separar la coordinación de la ejecución**. El VPS no debería ser el lugar donde vive toda la carga pesada, sino el centro de control que dirige una red de trabajadores aislados. De esta manera, se consigue:

- reducir consumo de CPU y RAM en el nodo principal,
- evitar bloqueos por procesos largos,
- aislar fallos,
- mejorar la trazabilidad,
- y permitir que la plataforma crezca sin rediseñarse por completo.

En 2026, la arquitectura más razonable para este tipo de sistema se apoya en **workflows declarativos, agentes especializados y verificación automática**, no en un único modelo o servicio todopoderoso. La autonomía real no viene de dejar actuar libremente a un LLM, sino de combinarlo con límites, políticas, herramientas y observabilidad.

---

## 2. Arquitectura base: control plane ligero + worker plane efímero

La arquitectura más eficiente para un VPS consiste en dividir el sistema en dos capas:

### 2.1. Control plane ligero
El control plane es el cerebro del sistema. Debe ser pequeño, estable y siempre disponible. Sus componentes principales serían:

- **API de entrada** para recibir tickets, requisitos o eventos externos.
- **Cola de trabajos** para desacoplar solicitudes y ejecución.
- **Base de datos principal** para estado, historial y metadatos.
- **Scheduler** para decidir qué tarea ejecutar y cuándo.
- **Orquestador de workflows** para manejar estados, dependencias y reintentos.
- **Panel de observabilidad** para ver qué está pasando en tiempo real.

Este plano debe mantenerse lo más simple posible. En un VPS, la tentación de meter demasiados servicios termina provocando fragilidad operativa, presión de memoria y mantenimiento complejo.

### 2.2. Worker plane efímero
Los workers son los encargados de ejecutar las tareas pesadas. Deben ser:

- **efímeros**, es decir, creados solo cuando hay trabajo;
- **aislados**, con sandbox y límites;
- **reproducibles**, usando imágenes o entornos controlados;
- **especializados**, para tareas concretas como tests, análisis o generación de código.

Ejemplos de trabajos para workers:

- correr unit tests e integración,
- ejecutar linters y formatters,
- realizar análisis estático,
- generar código o refactors,
- construir contenedores,
- validar seguridad,
- generar documentación,
- comparar diffs o aplicar cambios.

### 2.3. Ventajas del modelo separado
Separar control y ejecución ofrece varias ventajas relevantes:

- **Menor impacto de fallos**: si un worker se rompe, el control plane sigue vivo.
- **Escalabilidad por tarea**: se pueden tener workers distintos para builds, pruebas o análisis.
- **Mejor uso del VPS**: el nodo principal no se satura con procesos largos.
- **Mayor control de seguridad**: cada tarea corre en un contenedor con permisos limitados.
- **Facilidad de observación**: cada ejecución puede registrarse de forma independiente.

### 2.4. Conclusión de arquitectura
Para un VPS pequeño o medio, la forma más sólida no es un sistema gigante, sino una base ligera y bien orquestada. Lo correcto es tratar el VPS como un **centro de coordinación confiable**, no como un clúster completo.

---

## 3. Stack recomendado para máxima eficiencia en VPS pequeños o medios

La selección tecnológica debe priorizar simplicidad operativa, bajo consumo y facilidad de recuperación.

### 3.1. Contenedores: Docker o Podman
La primera decisión es contenerizar todo lo posible. Las opciones más prácticas son:

- **Docker**, por madurez y compatibilidad general.
- **Podman**, si se quiere más alineación con rootless y seguridad.

En un VPS, Docker suele ser la opción más directa y fácil de operar. Podman puede ser ventajoso si se busca reducir privilegios y mejorar el aislamiento.

### 3.2. Base de datos: PostgreSQL
PostgreSQL es la pieza central ideal para:

- estado de workflows,
- metadatos de tareas,
- historial de ejecuciones,
- decisiones arquitectónicas,
- control de versiones internas,
- memoria estructurada,
- y eventualmente vectores si se usa `pgvector`.

Es robusto, ampliamente conocido, fácil de respaldar y suficientemente flexible para actuar como núcleo de estado.

### 3.3. Cola o bus de mensajes: Redis o NATS
Para la comunicación entre componentes, las opciones más eficientes en un VPS son:

- **Redis**, ideal para colas simples, rapidez y bajo esfuerzo operativo.
- **NATS**, útil si se quiere un sistema de mensajería más elegante y escalable.

Si el entorno es pequeño, **Redis + workers en cola** suele ser suficiente y muy eficaz. NATS aporta más estructura, pero también más complejidad.

### 3.4. Orquestación de workflows
Para manejar estados complejos, reintentos y pasos secuenciales, conviene un motor de workflows. Las opciones maduras incluyen:

- **Temporal/Cadence** para orquestación robusta de procesos largos.
- **Nomad** si se quiere también una capa ligera de scheduling.
- **systemd + docker compose** para setups mínimos y control manual.

En VPS modestos, muchas veces la mejor relación simplicidad/beneficio es:

- `docker compose` para servicios base,
- `systemd` para servicios persistentes,
- una cola interna para jobs,
- y lógica de workflow propia si el caso de uso no justifica una plataforma más pesada.

### 3.5. Runtime de agentes LLM
La capa de agentes debe ser modular. No conviene un único “superagente”. Lo más eficiente es separar roles:

- agente de clasificación/routing,
- agente planificador,
- agente programador,
- agente revisor,
- agente de pruebas,
- agente de documentación,
- agente de aprendizaje/memoria.

Cada agente puede usar el modelo adecuado según coste y complejidad.

### 3.6. Recomendación práctica de stack mínimo
Si el VPS es pequeño o medio, una base eficiente sería:

- Docker o Podman,
- PostgreSQL,
- Redis,
- workers en contenedores,
- API ligera,
- observabilidad básica,
- y una integración externa para inferencia de LLM si hace falta.

Esta configuración ofrece una buena combinación de control, coste y facilidad de operación.

---

## 4. Diseño del flujo autónomo: planificar → implementar → validar → desplegar → aprender

Una fábrica autónoma necesita una tubería de trabajo clara. El error más común es diseñar un sistema demasiado libre y poco controlado. La autonomía útil aparece cuando el flujo es explícito y cada etapa tiene condiciones de entrada y salida.

### 4.1. Intake: entrada de tareas
La entrada puede venir de:

- issues de GitHub/GitLab,
- tickets internos,
- solicitudes de producto,
- alarmas operativas,
- tareas programadas,
- cambios en dependencias o seguridad.

El módulo de intake debe normalizar el problema y convertirlo en un objeto de trabajo con:

- título,
- descripción,
- prioridad,
- contexto asociado,
- repositorios afectados,
- restricciones,
- criterios de éxito,
- nivel de riesgo.

### 4.2. Planner: descomposición del objetivo
El planner transforma una necesidad general en subtareas concretas. Debe producir algo estructurado, no texto libre. Por ejemplo:

- analizar impacto,
- localizar archivos afectados,
- proponer enfoque de implementación,
- definir pruebas necesarias,
- estimar riesgos,
- determinar si requiere aprobación humana.

La planificación debe estar basada en **schemas JSON**, no en prompts vagos. Esto permite automatizar validaciones y reducir ambigüedad.

### 4.3. Coder: ejecución de cambios
El coder trabaja sobre una rama aislada o un workspace temporal. Sus funciones son:

- aplicar cambios mínimos,
- conservar estilo del proyecto,
- seguir convenciones,
- generar diffs manejables,
- no hacer refactors innecesarios.

Aquí es esencial el uso de herramientas deterministas para:

- editar archivos,
- formatear código,
- calcular diffs,
- validar estructura.

El modelo no debe “imaginar” el estado del repositorio; debe trabajar sobre el repo real y herramientas concretas.

### 4.4. Reviewer/Tester: verificación automática
Antes de cualquier merge o despliegue, el sistema debe validar:

- linting,
- tests unitarios,
- tests de integración,
- análisis estático,
- escaneo de dependencias,
- seguridad básica,
- formato del código,
- consistencia con políticas.

El revisor automático idealmente debe incluir una fase “hostil”, en la que otro agente o job intenta encontrar fallos, regresiones o violaciones de política.

### 4.5. Deployer: publicación controlada
Si todo pasa, el despliegue puede ejecutarse automáticamente en staging y, según política, en producción. Este paso debe incluir:

- rollout progresivo,
- health checks,
- posibilidad de rollback,
- registro de versión,
- notas de cambio.

La idea es que despliegue no signifique “desplegar sin control”, sino “publicar bajo condiciones verificadas”.

### 4.6. Learner: aprendizaje del sistema
La fábrica debe aprender de lo que hace. Debe almacenar:

- tareas exitosas,
- fallos frecuentes,
- patrones de solución,
- archivos sensibles o delicados,
- decisiones arquitectónicas,
- tiempos de ejecución,
- costes por tipo de job.

Este aprendizaje no debe convertirse en una memoria infinita. Debe ser una memoria curada, accesible y versionada.

---

## 5. Uso de LLMs: orquestación híbrida y modelos especializados

La forma más eficiente de operar una fábrica autónoma en un VPS no es usar un único modelo para todo, sino una arquitectura híbrida.

### 5.1. Modelo rápido y barato
Se usa para tareas repetitivas y de bajo coste:

- clasificar tickets,
- extraer campos,
- enrutar tareas,
- resumir logs,
- detectar tipo de incidente,
- normalizar entradas.

Este modelo debe ser rápido y barato porque se usará mucho.

### 5.2. Modelo más capaz
Se reserva para tareas complejas:

- diseño de soluciones,
- refactorizaciones extensas,
- análisis de arquitectura,
- revisión de cambios delicados,
- generación de propuestas complejas.

No debe usarse indiscriminadamente, porque encarece el sistema y aumenta latencia.

### 5.3. Embeddings y búsqueda semántica
La búsqueda semántica debe usar un servicio especializado para embeddings. Su propósito es:

- recuperar documentación relevante,
- localizar decisiones antiguas,
- encontrar patrones previos,
- buscar archivos relacionados,
- soportar RAG.

### 5.4. Herramientas deterministas
Hay muchas tareas que no deben delegarse al LLM:

- diffing,
- formateo,
- compilación,
- tests,
- validación de JSON,
- análisis de seguridad,
- comprobaciones de políticas,
- cálculo de hashes,
- lectura de archivos.

Esto reduce al mínimo las alucinaciones y mejora la confiabilidad.

### 5.5. Recomendación operativa
En un VPS limitado, lo más sensato es:

- coordinar el sistema localmente,
- externalizar inferencia si el hardware no acompaña,
- conservar el VPS para estado, orquestación y despliegue,
- evitar alojar modelos pesados en el mismo nodo si comprometen la estabilidad.

---

## 6. Memoria y conocimiento: RAG bien hecho, no memoria infinita

Una fábrica autónoma depende de recordar lo importante, pero no de cargar todo siempre en contexto.

### 6.1. Qué debe recordar
El sistema debe guardar:

- estructura del código base,
- convenciones del proyecto,
- decisiones arquitectónicas,
- historial de bugs y correcciones,
- patrones de diseño usados,
- tests relevantes,
- documentación,
- runbooks operativos,
- incidentes y su resolución.

### 6.2. Enfoque correcto: RAG
La mejor práctica es usar **Retrieval-Augmented Generation**:

- indexar repositorios,
- indexar issues y PRs,
- indexar documentación,
- indexar runbooks,
- indexar decisiones técnicas.

Luego, cuando una tarea llegue, se recupera solo el contexto relevante.

### 6.3. Memoria corta y memoria larga
Conviene separar:

- **memoria corta**: contexto actual de la tarea, estado de ejecución, variables temporales;
- **memoria larga**: decisiones y conocimiento persistente.

Esta separación evita sobrecargar al modelo y mejora precisión.

### 6.4. Implementación práctica
Una implementación muy razonable en VPS es:

- **PostgreSQL** para estado estructurado,
- **pgvector** para embeddings,
- tablas documentales para decisiones y runbooks,
- indexación incremental de repositorios.

Esta solución reduce la complejidad de operar múltiples sistemas de almacenamiento.

### 6.5. Riesgo común
El error más frecuente es meter demasiada información en el contexto del agente. Eso produce:

- costes altos,
- respuestas más lentas,
- confusión,
- y peores decisiones.

La solución no es más contexto, sino **mejor recuperación y mejores filtros**.

---

## 7. Automatización de calidad: tests, seguridad y verificación antes de cualquier merge

Una fábrica de software autónoma solo tiene sentido si produce cambios confiables. La calidad debe estar automatizada de forma obligatoria.

### 7.1. Verificaciones mínimas
Cada cambio debería pasar por:

- formatters,
- linters,
- pruebas unitarias,
- pruebas de integración cuando aplique,
- análisis estático,
- escaneo de dependencias vulnerables,
- secret scanning,
- validación de configuración,
- políticas de infraestructura si toca IaC.

### 7.2. Verificación por agentes
Una estrategia muy potente es usar un segundo agente o job como verificador agresivo. Su misión es:

- buscar errores,
- encontrar rutas no cubiertas,
- detectar regresiones,
- probar casos límite,
- revisar seguridad básica,
- evaluar si el cambio rompe contratos existentes.

Esto crea un patrón tipo **red team / blue team** aplicado al código.

### 7.3. Gates de aprobación
No todo debe pasar automáticamente a producción. Debe haber políticas como:

- auto-merge solo para cambios de bajo riesgo,
- aprobación humana para cambios críticos,
- bloqueo automático si hay fallos de seguridad,
- revisión manual si el diff supera cierto tamaño.

### 7.4. Evidencias y trazabilidad
Cada ejecución debe dejar evidencia de:

- qué cambió,
- por qué cambió,
- qué pruebas se hicieron,
- qué pasó exactamente,
- quién o qué aprobó la publicación.

Esto es fundamental tanto para depuración como para auditoría.

### 7.5. Beneficio real
El valor de esta capa no es solo evitar bugs, sino permitir que la autonomía sea segura y repetible. Sin calidad automatizada, la fábrica se convierte en una fuente de deuda técnica.

---

## 8. Aislamiento y seguridad: sandbox, privilegios mínimos y cero confianza

En una fábrica autónoma, la seguridad es parte del diseño, no una capa posterior.

### 8.1. Sandbox por tarea
Cada ejecución sensible debe correr en un entorno aislado:

- contenedor sin privilegios,
- filesystem restringido,
- red limitada,
- tiempo máximo de ejecución,
- límites de CPU y RAM,
- acceso temporal a secretos solo cuando sea imprescindible.

### 8.2. Principio de mínimo privilegio
Cada componente debe tener solo los permisos estrictamente necesarios. Por ejemplo:

- el agente no debe tener acceso directo a producción,
- los secretos no deben estar expuestos permanentemente,
- el worker no debe poder alterar el control plane,
- la red de construcción no debe ser libre por defecto.

### 8.3. Separación de entornos
Debe haber una separación clara entre:

- desarrollo,
- staging,
- producción.

Esto reduce el impacto de errores y mejora la trazabilidad del ciclo de vida.

### 8.4. Auditoría completa
Debe registrarse todo lo importante:

- prompts,
- tool calls,
- diffs aplicados,
- decisiones automatizadas,
- errores,
- aprobaciones,
- despliegues.

Esto no solo sirve para seguridad, también para aprendizaje del sistema.

### 8.5. Política de rollback
Toda publicación debe poder revertirse. El rollback no puede ser una opción manual improvisada, sino un camino normal del sistema.

### 8.6. Enfoque correcto en 2026
La forma seria de hacer esto es tratar al LLM como un generador de propuestas, no como una autoridad privilegiada. El modelo propone; las herramientas validan; las políticas deciden.

---

## 9. Observabilidad total: logs, trazas y métricas de negocio

Sin observabilidad, una fábrica autónoma es una caja negra difícil de operar y costosa de mantener.

### 9.1. Qué debe observarse
No basta con ver CPU y RAM. También hay que registrar:

- tiempos por workflow,
- tasas de éxito y fracaso,
- coste por tarea,
- número de reintentos,
- latencia por paso,
- uso de herramientas,
- respuestas de modelos,
- volumen de diffs,
- motivos de rechazo,
- cuellos de botella.

### 9.2. Logs estructurados
Los logs deben estar en formato estructurado, preferiblemente JSON, para poder filtrar y correlacionar eventos. Cada evento debería incluir:

- ID de tarea,
- tipo de paso,
- timestamp,
- componente,
- resultado,
- duración,
- errores asociados.

### 9.3. Trazabilidad por correlación
Cada solicitud debe generar un identificador de correlación que viaje por todo el sistema. Así se puede seguir el recorrido completo de una tarea desde el intake hasta el despliegue.

### 9.4. Dashboards simples
En VPS, la combinación práctica suele ser:

- **Prometheus** para métricas,
- **Grafana** para visualización,
- **Loki** o equivalente para logs,
- trazas si el volumen lo justifica.

No hace falta una plataforma gigantesca, pero sí una vista clara del estado del sistema.

### 9.5. Por qué es esencial
Sin esta capa, no podrás saber si el problema está en:

- el modelo,
- la cola,
- el repositorio,
- los tests,
- la red,
- el runner,
- o la lógica de políticas.

Una fábrica autónoma sin observabilidad no puede optimizarse ni confiarse.

---

## 10. Eficiencia operativa: colas, caché, batching y tareas incrementales

La eficiencia en un VPS depende tanto de la arquitectura como del estilo de ejecución.

### 10.1. Colas asíncronas
Las llamadas directas y bloqueantes son enemigas de la eficiencia. La fábrica debe trabajar con colas para:

- desacoplar entrada y ejecución,
- absorber picos,
- priorizar tareas,
- reintentar fallos sin bloquear al resto.

### 10.2. Batching
Cuando haya tareas similares, conviene agruparlas. Por ejemplo:

- varias validaciones juntas,
- varios análisis de dependencias,
- varios resúmenes,
- varias indexaciones.

Esto reduce overhead y mejora el uso del modelo o del worker.

### 10.3. Caché
Conviene cachear:

- resultados de análisis,
- embeddings ya calculados,
- outputs de pasos repetidos,
- artefactos de build,
- consultas frecuentes de conocimiento.

La caché debe invalidarse correctamente, pero bien usada reduce mucho el coste.

### 10.4. Incrementalidad
No hay que rehacer todo ante cada cambio. Debe preferirse:

- builds incrementales,
- tests selectivos,
- análisis de delta,
- indexación parcial,
- revalidación solo de lo afectado.

### 10.5. Reuso de entornos
Crear contenedores y entornos desde cero en cada paso puede ser caro. Se puede optimizar mediante:

- imágenes base reutilizables,
- capas precocinadas,
- runners persistentes cuando sea seguro,
- limpieza automática de recursos.

### 10.6. Minimizar invocaciones al LLM
Una de las mayores fuentes de coste es pedir al modelo trabajo innecesario. Para evitarlo:

- clasificar antes de preguntar,
- usar reglas simples para tareas simples,
- recuperar contexto solo cuando sea útil,
- no repetir análisis ya hechos.

---

## 11. Plan de implementación realista en un VPS de 2026

La mejor manera de construir este sistema no es intentar una solución final desde el inicio, sino evolucionar por fases.

### 11.1. Fase 1: base operativa
Objetivo: tener una plataforma funcional mínima.

Componentes:
- repositorio de código,
- API básica,
- PostgreSQL,
- Redis,
- workers en cola,
- ejecución de jobs,
- CI/CD básico.

Resultado esperado:
- tareas entrantes,
- ejecución automática,
- pruebas básicas,
- logging mínimo.

### 11.2. Fase 2: agentes funcionales
Objetivo: introducir especialización.

Componentes:
- planner,
- coder,
- reviewer,
- tester,
- indexador de conocimiento,
- memoria estructurada.

Resultado esperado:
- flujo planificar → modificar → verificar,
- tareas más autónomas,
- menor intervención manual.

### 11.3. Fase 3: verificación avanzada y sandboxing
Objetivo: reforzar seguridad y calidad.

Componentes:
- sandbox fuerte,
- escaneo de dependencias,
- políticas de merge,
- validación de IaC,
- approval gates,
- auditoría completa.

Resultado esperado:
- menor riesgo,
- despliegues más confiables,
- mejor control de errores.

### 11.4. Fase 4: autonomía parcial
Objetivo: automatizar lo rutinario manteniendo control humano sobre lo crítico.

Componentes:
- auto-merge para tareas de bajo riesgo,
- aprobación humana condicional,
- escalado automático de incidentes,
- aprendizaje de patrones.

Resultado esperado:
- productividad alta,
- intervención humana solo donde aporta valor.

### 11.5. Fase 5: optimización continua
Objetivo: reducir coste y aumentar eficiencia.

Componentes:
- batching,
- caché,
- mejora de prompts y schemas,
- selección inteligente de modelos,
- priorización dinámica,
- aprendizaje continuo.

Resultado esperado:
- menos coste por tarea,
- mejor tiempo de respuesta,
- mayor estabilidad operativa.

---

## 12. Recomendación final de diseño

Si tuviera que montar esta fábrica de software autónoma en un VPS, la construiría con estos principios:

1. **Separación estricta entre coordinación y ejecución**.  
   El VPS aloja el control plane; los trabajos pesados corren en workers efímeros.

2. **Stack mínimo y robusto**.  
   PostgreSQL, Redis, contenedores, workflows ligeros y observabilidad suficiente.

3. **Agentes especializados, no un agente único**.  
   Planner, coder, reviewer, tester y learner con responsabilidades claras.

4. **Memoria curada con RAG**.  
   Recuperar solo el contexto necesario y evitar contextos gigantes.

5. **Verificación obligatoria**.  
   Nada se mergea o despliega sin tests, políticas y checks.

6. **Sandbox y privilegios mínimos**.  
   Cada tarea en entorno aislado y con cero confianza por defecto.

7. **Observabilidad total**.  
   Logs estructurados, métricas, trazas y auditoría de decisiones.

8. **Evolución por fases**.  
   Primero confiable, luego autónoma, luego optimizada.

---

## 13. Conclusión

Una fábrica de software autónoma en un VPS sí puede funcionar de manera eficiente, pero solo si se diseña con disciplina operativa. La clave no es concentrar inteligencia en un único agente, sino distribuir responsabilidades entre componentes ligeros, estados explícitos, herramientas deterministas y verificaciones automáticas.

La estrategia más sólida en 2026 es una combinación de:

- **control plane mínimo**,
- **workers efímeros**,
- **LLMs especializados**,
- **RAG bien implementado**,
- **políticas y guardrails**,
- **sandboxing fuerte**,
- **observabilidad completa**,
- y **automatización incremental**.

En resumen: si el objetivo es una fábrica autónoma eficiente en un VPS, la mejor decisión es construir una plataforma que sea primero **estable**, luego **auditable**, después **autónoma**, y finalmente **optimizada**. Esa secuencia es la que permite que el sistema crezca sin volverse inmanejable.