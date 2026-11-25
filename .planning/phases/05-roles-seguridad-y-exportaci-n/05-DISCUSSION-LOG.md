# Phase 5: Roles, seguridad y exportación - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-11-24
**Phase:** 5 - Roles, seguridad y exportación
**Mode:** --all (auto-selección de todas las áreas grises, discusión interactiva)
**Areas discussed:** Mapa de permisos por rol, Cuentas de usuario, Salvaguardas Ley 1581, Documentos de exportación

---

## Mapa de permisos por rol

### Pregunta 1: ¿Cómo se materializa "operación ve solo sus casos asignados"?

| Option | Description | Selected |
|--------|-------------|----------|
| Vista dedicada "Mis casos" | El rol operación no ve el tablero general; entra a vista propia con solo lo asignado | |
| Tablero filtrado forzoso | El tablero se filtra automáticamente por responsable para operación | |
| Tablero completo + Mis casos | Ve todo el tablero (solo lectura) + "Mis casos"; registra evidencia solo en lo suyo | ✓ |

**User's choice:** Opción 3 (texto libre): "prefiero la 3 para que haya transversalidad de la información y en caso de un funcionario no esté otros puedan ver qué había pendiente"
**Notes:** La transversalidad de la información es el criterio rector — visibilidad universal, acciones restringidas.

### Pregunta 2: ¿Quién genera los 4 documentos de exportación?

| Option | Description | Selected |
|--------|-------------|----------|
| Escalonado por rol | Consulta: ficha. Decisión: ficha+informe+comparativo. Admin: todo (Excel crudo). Operación: nada | ✓ |
| Todo menos operación | Consulta, decisión y administración exportan los 4 | |
| Solo decisión y admin | Consulta es estrictamente lectura en pantalla | |

**User's choice:** Escalonado por rol

### Pregunta 3: ¿El rol consulta ve el video del evento?

| Option | Description | Selected |
|--------|-------------|----------|
| Todos ven el video | El video es parte de la explicación del caso | ✓ |
| Video sin consulta | Minimiza exposición de datos personales | |
| Consulta con aviso | Video con aviso de uso restringido/registro | |

**User's choice:** Todos ven el video

### Pregunta 4: ¿Qué administra el rol administración (además de usuarios)?

| Option | Description | Selected |
|--------|-------------|----------|
| Todo lo de /admin | Usuarios + catálogo + ingesta + parámetros de bandas | ✓ |
| Usuarios y catálogo | La ingesta queda operada por TI de ENRUTA fuera de la UI | |
| Catálogo también decisión | Quien decide también edita el catálogo | |

**User's choice:** Todo lo de /admin

---

## Cuentas de usuario

### Pregunta 1: ¿Cómo se crean y gestionan las cuentas?

| Option | Description | Selected |
|--------|-------------|----------|
| Admin los crea en la UI | Nombre, usuario, contraseña, rol desde la pantalla de usuarios | ✓ |
| Seed + admin edita | Nacen en carga inicial; admin solo desactiva o cambia rol | |
| TI de ENRUTA por CLI | Fuera de la aplicación | |

**User's choice:** Admin los crea en la UI

### Pregunta 2: ¿Qué pasa cuando un funcionario olvida su contraseña?

| Option | Description | Selected |
|--------|-------------|----------|
| Admin reinicia | Asigna contraseña temporal desde la pantalla de usuarios | ✓ |
| Autoservicio por email | Requiere SMTP y cuentas corporativas | |

**User's choice:** Admin reinicia

### Pregunta 3: ¿Cómo se maneja la sesión (equipos compartidos)?

| Option | Description | Selected |
|--------|-------------|----------|
| Logout + expira sola | Botón visible + expiración por inactividad (~30 min) | ✓ |
| Solo logout manual | La sesión queda abierta hasta cerrarla | |
| Muere al cerrar navegador | Cookie de sesión; entrar cada vez | |

**User's choice:** Logout + expira sola

### Pregunta 4: ¿Un usuario puede tener más de un rol?

| Option | Description | Selected |
|--------|-------------|----------|
| Un rol por usuario | Simple de entender y de auditar | ✓ |
| Varios roles posibles | Útil si la misma persona decide y ejecuta | |

**User's choice:** Un rol por usuario

---

## Salvaguardas Ley 1581

### Pregunta 1: ¿Qué nivel de seguridad exige el piloto? ([POR CONFIRMAR])

| Option | Description | Selected |
|--------|-------------|----------|
| Básico proporcional | Hash + roles + sesión | |
| Básico + bitácora | Lo anterior + bitácora de accesos a video y evidencias | ✓ |
| Nivel producción | + HTTPS obligatorio, retención, aviso formal | |

**User's choice:** Pidió recomendación ("qué me recomiendas, teniendo en cuenta que mañana debo mostrar un demo"). Recomendación del agente: Básico + bitácora — el básico es invisible pero indispensable; la bitácora es barata y se convierte en diferenciador demostrable de salvaguarda de habeas data; el nivel producción no vale la pena hoy (HTTPS es del despliegue de ENRUTA; con datos simulados el riesgo es bajo). La usuaria aceptó la recomendación.
**Notes:** La demo del día siguiente fue la restricción de tiempo declarada.

### Pregunta 2: ¿Cómo funciona la bitácora?

| Option | Description | Selected |
|--------|-------------|----------|
| Automática en BD | Registra cada visualización de video y descarga | |
| Solo descargas | Registra solo descargas/exportaciones de evidencia | ✓ |

**User's choice:** Solo descargas

### Pregunta 3: ¿Comunicamos el tratamiento de datos en la interfaz?

| Option | Description | Selected |
|--------|-------------|----------|
| Aviso login + docs | Aviso breve en login + nota en documentos con datos de personas | ✓ |
| Aviso global al pie | Un solo aviso permanente al pie de la app | |
| Sin avisos aún | Los textos legales se definen con la Secretaría después | |

**User's choice:** Aviso login + docs

---

## Documentos de exportación

### Pregunta 1: ¿Formato del informe de decisiones (EXPORT-02)?

| Option | Description | Selected |
|--------|-------------|----------|
| Excel y PDF | El usuario elige el formato al exportar | |
| Solo Excel | El comité lo proyecta desde la hoja de cálculo | ✓ |
| Solo PDF | Documento formal; el análisis libre queda en el Excel crudo | |

**User's choice:** Solo Excel

### Pregunta 2: ¿Qué periodo cubre el informe?

| Option | Description | Selected |
|--------|-------------|----------|
| Mes del tablero | Mismo selector de mes existente | |
| Rango libre | Selector propio con rango de fechas libre (ej. feb–oct) | ✓ |
| Mes o todo | Por defecto el mes, opción de histórico completo | |

**User's choice:** Rango libre

### Pregunta 3: ¿Qué incluye el Excel crudo (EXPORT-04)?

| Option | Description | Selected |
|--------|-------------|----------|
| 3 hojas completas | Eventos + decisiones con ejecución + catálogos | ✓ |
| Solo eventos | Una hoja con eventos crudos | |
| Eventos + decisiones | Dos hojas, sin catálogos | |

**User's choice:** 3 hojas completas

### Pregunta 4: ¿Los documentos llevan la marca de datos simulados?

| Option | Description | Selected |
|--------|-------------|----------|
| Marcados siempre | Marca "DATOS SIMULADOS" en todos los documentos | ✓ |
| Solo PDFs | Ficha y comparativo marcados; Excel crudo limpio | |
| Sin marca | Quien exporta ya sabe qué entrega | |

**User's choice:** Marcados siempre

---

## the agent's Discretion

- Mecánica técnica de sesión (cookies vs tokens), hash y política de contraseñas.
- Librerías de PDF/Excel y estructura interna de plantillas.
- Endpoints, DTOs, modelo de usuarios/roles, bootstrap del primer admin.
- Ubicación de botones de exportación y detalle de la vista "Mis casos".

## Deferred Ideas

- Política formal de retención de videos/evidencias y textos legales de privacidad: se definirán con la Secretaría / oficial de datos (fuera del alcance del piloto; la app queda preparada con bitácora y avisos).
- HTTPS: nota de despliegue para el servidor donde ENRUTA publique la aplicación (configuración, no código).
