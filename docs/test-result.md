 ▕  127.0.0.1:54762 - "GET /api/prioridades?anio=2026&mes=10&offset=0&limit=25 HTTP/1.1" 500
 ▕  Exception in ASGI application
Traceback (most recent call last):
  File "C:\Users\carna\Documents\Cali_Previene\backend\.venv\Lib\site-packages\uvicorn\protocols\http\httptools_impl.py", line 422, in run_asgi
    result = await app(  # type: ignore[func-returns-value]
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
        self.scope, self.receive, self.send
        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    )
    ^
  File "C:\Users\carna\Documents\Cali_Previene\backend\.venv\Lib\site-packages\uvicorn\middleware\proxy_headers.py", line 63, in __call__
    return await self.app(scope, receive, send)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Users\carna\Documents\Cali_Previene\backend\.venv\Lib\site-packages\fastapi\applications.py", line 1194, in __call__
    await super().__call__(scope, receive, send)
  File "C:\Users\carna\Documents\Cali_Previene\backend\.venv\Lib\site-packages\starlette\applications.py", line 96, in __call__
    await self.middleware_stack(scope, receive, send)
  File "C:\Users\carna\Documents\Cali_Previene\backend\.venv\Lib\site-packages\starlette\middleware\errors.py", line 186, in __call__
    raise exc
  File "C:\Users\carna\Documents\Cali_Previene\backend\.venv\Lib\site-packages\starlette\middleware\errors.py", line 164, in __call__
    await self.app(scope, receive, _send)
  File "C:\Users\carna\Documents\Cali_Previene\backend\.venv\Lib\site-packages\fastapi\telemetry\_asgi.py", line 151, in __call__
    await self.app(scope, receive, send)
  File "C:\Users\carna\Documents\Cali_Previene\backend\.venv\Lib\site-packages\starlette\middleware\exceptions.py", line 63, in __call__
    await wrap_app_handling_exceptions(self.app, conn)(scope, receive, send)
  File "C:\Users\carna\Documents\Cali_Previene\backend\.venv\Lib\site-packages\starlette\_exception_handler.py", line 53, in wrapped_app
    raise exc
  File "C:\Users\carna\Documents\Cali_Previene\backend\.venv\Lib\site-packages\starlette\_exception_handler.py", line 42, in wrapped_app
    await app(scope, receive, sender)
  File "C:\Users\carna\Documents\Cali_Previene\backend\.venv\Lib\site-packages\fastapi\middleware\asyncexitstack.py", line 18, in __call__
    await self.app(scope, receive, send)
  File "C:\Users\carna\Documents\Cali_Previene\backend\.venv\Lib\site-packages\starlette\routing.py", line 683, in __call__
    await self.middleware_stack(scope, receive, send)
  File "C:\Users\carna\Documents\Cali_Previene\backend\.venv\Lib\site-packages\fastapi\routing.py", line 2811, in app
    await route.handle(scope, receive, send)
  File "C:\Users\carna\Documents\Cali_Previene\backend\.venv\Lib\site-packages\fastapi\routing.py", line 1839, in handle
    await self.original_router.handle(scope, receive, send)
  File "C:\Users\carna\Documents\Cali_Previene\backend\.venv\Lib\site-packages\fastapi\routing.py", line 2894, in handle
    await included_router._handle_selected(scope, receive, send)
  File "C:\Users\carna\Documents\Cali_Previene\backend\.venv\Lib\site-packages\fastapi\routing.py", line 1865, in _handle_selected
    await original_route.handle(scope, receive, send)
  File "C:\Users\carna\Documents\Cali_Previene\backend\.venv\Lib\site-packages\fastapi\routing.py", line 1328, in handle
    await effective_context.app(scope, receive, send)
  File "C:\Users\carna\Documents\Cali_Previene\backend\.venv\Lib\site-packages\fastapi\routing.py", line 166, in app
    await wrap_app_handling_exceptions(app, request)(scope, receive, send)
  File "C:\Users\carna\Documents\Cali_Previene\backend\.venv\Lib\site-packages\starlette\_exception_handler.py", line 53, in wrapped_app
    raise exc
  File "C:\Users\carna\Documents\Cali_Previene\backend\.venv\Lib\site-packages\starlette\_exception_handler.py", line 42, in wrapped_app
    await app(scope, receive, sender)
  File "C:\Users\carna\Documents\Cali_Previene\backend\.venv\Lib\site-packages\fastapi\routing.py", line 152, in app
    response = await f(request)
               ^^^^^^^^^^^^^^^^
  File "C:\Users\carna\Documents\Cali_Previene\backend\.venv\Lib\site-packages\fastapi\routing.py", line 745, in app
    raw_response = await run_endpoint_function(
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    ...<3 lines>...
    )
    ^
  File "C:\Users\carna\Documents\Cali_Previene\backend\.venv\Lib\site-packages\fastapi\routing.py", line 374, in run_endpoint_function
    return await run_in_threadpool(
           ^^^^^^^^^^^^^^^^^^^^^^^^
        _run_sync_endpoint, function=dependant.call, arguments=values
        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    )
    ^
  File "C:\Users\carna\Documents\Cali_Previene\backend\.venv\Lib\site-packages\starlette\concurrency.py", line 34, in run_in_threadpool
    return await anyio.to_thread.run_sync(func)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Users\carna\Documents\Cali_Previene\backend\.venv\Lib\site-packages\anyio\to_thread.py", line 65, in run_sync
    return await get_async_backend().run_sync_in_worker_thread(
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
        func, args, abandon_on_cancel=abandon_on_cancel, limiter=limiter
        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    )
    ^
  File "C:\Users\carna\Documents\Cali_Previene\backend\.venv\Lib\site-packages\anyio\_backends\_asyncio.py", line 2779, in run_sync_in_worker_thread
    return await future
           ^^^^^^^^^^^^
  File "C:\Users\carna\Documents\Cali_Previene\backend\.venv\Lib\site-packages\anyio\_backends\_asyncio.py", line 1124, in run
    result = context.run(func, *args)
  File "C:\Users\carna\Documents\Cali_Previene\backend\.venv\Lib\site-packages\fastapi\telemetry\_api.py", line 244, in _run_sync_endpoint
    return function(**arguments)
  File "C:\Users\carna\Documents\Cali_Previene\backend\app\routers\prioridades.py", line 47, in listar_prioridades
    return ServicioPriorizacion(session).prioridades(
           ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~^
        anio=anio,
        ^^^^^^^^^^
    ...<6 lines>...
        limit=limit,
        ^^^^^^^^^^^^
    )
    ^
  File "C:\Users\carna\Documents\Cali_Previene\backend\app\services\priorizacion.py", line 251, in prioridades
    id_prioritario, nombre_prioritario = self._actor_prioritario()
                                         ~~~~~~~~~~~~~~~~~~~~~~~^^
  File "C:\Users\carna\Documents\Cali_Previene\backend\app\services\priorizacion.py", line 197, in _actor_prioritario
    raise ActorPrioritarioAusente(
    ...<3 lines>...
    )
app.services.priorizacion.ActorPrioritarioAusente: El catálogo de actores viales no trae el actor prioritario 'Peatón'. Verifique que la base de datos esté correctamente enlazada y cargada.
 ▕  127.0.0.1:54763 - "GET /api/indicadores?anio=2026&mes=10&offset=0&limit=25 HTTP/1.1" 500
 ▕  Exception in ASGI application
Traceback (most recent call last):
  File "C:\Users\carna\Documents\Cali_Previene\backend\.venv\Lib\site-packages\uvicorn\protocols\http\httptools_impl.py", line 422, in run_asgi
    result = await app(  # type: ignore[func-returns-value]
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
        self.scope, self.receive, self.send
        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    )
    ^
  File "C:\Users\carna\Documents\Cali_Previene\backend\.venv\Lib\site-packages\uvicorn\middleware\proxy_headers.py", line 63, in __call__
    return await self.app(scope, receive, send)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Users\carna\Documents\Cali_Previene\backend\.venv\Lib\site-packages\fastapi\applications.py", line 1194, in __call__
    await super().__call__(scope, receive, send)
  File "C:\Users\carna\Documents\Cali_Previene\backend\.venv\Lib\site-packages\starlette\applications.py", line 96, in __call__
    await self.middleware_stack(scope, receive, send)
  File "C:\Users\carna\Documents\Cali_Previene\backend\.venv\Lib\site-packages\starlette\middleware\errors.py", line 186, in __call__
    raise exc
  File "C:\Users\carna\Documents\Cali_Previene\backend\.venv\Lib\site-packages\starlette\middleware\errors.py", line 164, in __call__
    await self.app(scope, receive, _send)
  File "C:\Users\carna\Documents\Cali_Previene\backend\.venv\Lib\site-packages\fastapi\telemetry\_asgi.py", line 151, in __call__
    await self.app(scope, receive, send)
  File "C:\Users\carna\Documents\Cali_Previene\backend\.venv\Lib\site-packages\starlette\middleware\exceptions.py", line 63, in __call__
    await wrap_app_handling_exceptions(self.app, conn)(scope, receive, send)
  File "C:\Users\carna\Documents\Cali_Previene\backend\.venv\Lib\site-packages\starlette\_exception_handler.py", line 53, in wrapped_app
    raise exc
  File "C:\Users\carna\Documents\Cali_Previene\backend\.venv\Lib\site-packages\starlette\_exception_handler.py", line 42, in wrapped_app
    await app(scope, receive, sender)
  File "C:\Users\carna\Documents\Cali_Previene\backend\.venv\Lib\site-packages\fastapi\middleware\asyncexitstack.py", line 18, in __call__
    await self.app(scope, receive, send)
  File "C:\Users\carna\Documents\Cali_Previene\backend\.venv\Lib\site-packages\starlette\routing.py", line 683, in __call__
    await self.middleware_stack(scope, receive, send)
  File "C:\Users\carna\Documents\Cali_Previene\backend\.venv\Lib\site-packages\fastapi\routing.py", line 2811, in app
    await route.handle(scope, receive, send)
  File "C:\Users\carna\Documents\Cali_Previene\backend\.venv\Lib\site-packages\fastapi\routing.py", line 1839, in handle
    await self.original_router.handle(scope, receive, send)
  File "C:\Users\carna\Documents\Cali_Previene\backend\.venv\Lib\site-packages\fastapi\routing.py", line 2894, in handle
    await included_router._handle_selected(scope, receive, send)
  File "C:\Users\carna\Documents\Cali_Previene\backend\.venv\Lib\site-packages\fastapi\routing.py", line 1865, in _handle_selected
    await original_route.handle(scope, receive, send)
  File "C:\Users\carna\Documents\Cali_Previene\backend\.venv\Lib\site-packages\fastapi\routing.py", line 1328, in handle
    await effective_context.app(scope, receive, send)
  File "C:\Users\carna\Documents\Cali_Previene\backend\.venv\Lib\site-packages\fastapi\routing.py", line 166, in app
    await wrap_app_handling_exceptions(app, request)(scope, receive, send)
  File "C:\Users\carna\Documents\Cali_Previene\backend\.venv\Lib\site-packages\starlette\_exception_handler.py", line 53, in wrapped_app
    raise exc
  File "C:\Users\carna\Documents\Cali_Previene\backend\.venv\Lib\site-packages\starlette\_exception_handler.py", line 42, in wrapped_app
    await app(scope, receive, sender)
  File "C:\Users\carna\Documents\Cali_Previene\backend\.venv\Lib\site-packages\fastapi\routing.py", line 152, in app
    response = await f(request)
               ^^^^^^^^^^^^^^^^
  File "C:\Users\carna\Documents\Cali_Previene\backend\.venv\Lib\site-packages\fastapi\routing.py", line 745, in app
    raw_response = await run_endpoint_function(
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    ...<3 lines>...
    )
    ^
  File "C:\Users\carna\Documents\Cali_Previene\backend\.venv\Lib\site-packages\fastapi\routing.py", line 374, in run_endpoint_function
    return await run_in_threadpool(
           ^^^^^^^^^^^^^^^^^^^^^^^^
        _run_sync_endpoint, function=dependant.call, arguments=values
        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    )
    ^
  File "C:\Users\carna\Documents\Cali_Previene\backend\.venv\Lib\site-packages\starlette\concurrency.py", line 34, in run_in_threadpool
    return await anyio.to_thread.run_sync(func)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Users\carna\Documents\Cali_Previene\backend\.venv\Lib\site-packages\anyio\to_thread.py", line 65, in run_sync
    return await get_async_backend().run_sync_in_worker_thread(
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
        func, args, abandon_on_cancel=abandon_on_cancel, limiter=limiter
        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    )
    ^
  File "C:\Users\carna\Documents\Cali_Previene\backend\.venv\Lib\site-packages\anyio\_backends\_asyncio.py", line 2779, in run_sync_in_worker_thread
    return await future
           ^^^^^^^^^^^^
  File "C:\Users\carna\Documents\Cali_Previene\backend\.venv\Lib\site-packages\anyio\_backends\_asyncio.py", line 1124, in run
    result = context.run(func, *args)
  File "C:\Users\carna\Documents\Cali_Previene\backend\.venv\Lib\site-packages\fastapi\telemetry\_api.py", line 244, in _run_sync_endpoint
    return function(**arguments)
  File "C:\Users\carna\Documents\Cali_Previene\backend\app\routers\prioridades.py", line 87, in obtener_indicadores
    return ServicioPriorizacion(session).indicadores(
           ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~^
        anio=anio, mes=mes, interseccion_id=interseccion_id, actor_id=actor_id, franja=franja
        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    )
    ^
  File "C:\Users\carna\Documents\Cali_Previene\backend\app\services\priorizacion.py", line 472, in indicadores
    id_prioritario, _nombre_prioritario = self._actor_prioritario()
                                          ~~~~~~~~~~~~~~~~~~~~~~~^^
  File "C:\Users\carna\Documents\Cali_Previene\backend\app\services\priorizacion.py", line 197, in _actor_prioritario
    raise ActorPrioritarioAusente(
    ...<3 lines>...
    )
app.services.priorizacion.ActorPrioritarioAusente: El catálogo de actores viales no trae el actor prioritario 'Peatón'. Verifique que la base de datos esté correctamente enlazada y cargada.
