# ADR 0002: La página /admin sin autenticación — brecha transitoria ACEPTADA

- **Estado:** Aceptada (brecha transitoria con cierre obligatorio)
- **Fecha:** 2026-11-17
- **Decisores:** Melissa (Secretaría) + ENRUTA + agentes de IA
- **Requisitos:** diferida a los requisitos de rol de la Fase 5 (ROLE-01..03)

## Contexto

La página de administración (`/admin`) y los endpoints de ingesta
(`/api/admin/ingesta*`) **no tienen autenticación ni autorización** en la
Fase 1. El modelo de datos y la plataforma están diseñados para 4 roles
(funcionario, coordinador, analista, administrador), pero la autenticación
queda fuera del alcance de la fase de base técnica.

## Decisión

**Aceptar explícitamente la brecha durante el piloto**, bajo estas condiciones:

1. **Ejecución local únicamente:** la aplicación corre en el equipo de
   Melissa, con uvicorn escuchando en `127.0.0.1` — sin exposición de red.
2. **La brecha se registra aquí y nunca en silencio:** cualquier auditoría o
   despliegue debe ver este ADR antes de asumir que el sistema es multiusuario.
3. **Cierre explícito y verificable en la Fase 5** (requisitos ROLE-01..03):
   autenticación con los 4 roles, protección de `/admin` y de los endpoints
   de ingesta, y cumplimiento de la Ley 1581 de 2012 para los videos.

## Consecuencias

- ✅ La Fase 1 no arrastra la complejidad de identidad/roles antes de tiempo.
- ✅ El riesgo queda documentado con fecha, alcance y plan de cierre.
- ⚠ **NUNCA desplegar esta versión en un servidor accesible por red.** Si
  fuera necesario demostrar en otro equipo, usar la red local del equipo de
  Melissa y volver a cerrar la sesión al terminar.
- 🔒 Cierre en Fase 5: verificación de que `/admin` y `/api/admin/*` exigen
  sesión con rol autorizado.
