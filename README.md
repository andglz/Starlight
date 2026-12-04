# STARLIGHT — Plataforma de conciertos

Proyecto escolar desarrollado con Django y Bootstrap 5. Incluye catálogo público de conciertos, registro e inicio de sesión, compra simulada de boletos, dashboard administrativo y CRUD de conciertos. El diseño visual complementa Bootstrap con CSS propio.

## Requisitos
- Python 3.11 o superior
- Visual Studio Code (recomendado)
- Conexión a internet para cargar Bootstrap 5 y Google Fonts desde CDN (el CSS propio mantiene el diseño básico si no hay conexión)

## Instalación en Windows

1. Descomprime el ZIP.
2. Abre la carpeta `Starlight-main` en Visual Studio Code.
3. Abre Terminal > Nueva terminal.
4. Ejecuta:

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

5. Abre `http://127.0.0.1:8000/`.

Si Windows no reconoce `python`, intenta con `py` en los comandos de instalación.

## Accesos y permisos
- Los visitantes pueden consultar los conciertos.
- Los clientes registrados pueden iniciar sesión y realizar compras simuladas.
- Solo los usuarios con permisos de staff (administrador) pueden entrar al dashboard y crear, editar o eliminar conciertos.
- Para crear el administrador, utiliza `python manage.py createsuperuser`.

## Funcionalidades
- CRUD de conciertos: crear, consultar, editar y eliminar.
- Dashboard con indicadores de conciertos, usuarios, órdenes y boletos vendidos.
- Registro, inicio y cierre de sesión.
- Compra simulada con validación de disponibilidad.
- Historial de boletos del cliente.
- Mensajes de confirmación y errores.
- Diseño adaptable a computadora y celular.

## Importante
La compra es una simulación académica: no se conecta con bancos ni procesa pagos reales. La base de datos SQLite se crea automáticamente al ejecutar las migraciones.


## Diseños originales por concierto
En el formulario de administración puedes elegir el campo **Diseño del cartel**. Incluye cuatro conceptos iniciales para el catálogo: Stars (TOMBOCHIO), Editorial (Edición Especial), Clásico dorado (Herencia de Grandes) y Regional moderno (Cornelio Vega), además de Noir como alternativa. Cada estilo modifica el cartel de la tarjeta y la página de detalle. Los datos de fecha, sede, ciudad, precio y capacidad se capturan al registrar cada evento; no se inventan fechas ni presentaciones.

## Sprint 4: carrito y búsqueda por fechas

Se agregó un carrito persistente por usuario con los modelos `Cart` y `CartItem`. Cada artículo conserva el precio unitario que tenía el boleto cuando se agregó. El usuario puede agregar conciertos, actualizar cantidades y eliminar artículos; las vistas verifican que el artículo pertenezca al carrito del usuario autenticado. El subtotal y total se calculan en Django.

También se agregó a la página principal un filtro de conciertos por fecha inicial y final (`desde` y `hasta`). Al indicar ambas fechas, se muestran los conciertos cuya fecha cae dentro del periodo, incluyendo los extremos.

### Preparación

Desde la carpeta que contiene `manage.py`, ejecutar:

```bash
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Para ejecutar las pruebas automatizadas del carrito y del filtro:

```bash
python manage.py test events
```

El carrito requiere iniciar sesión. La migración nueva es `events/migrations/0003_cart_cartitem.py`.


## Sprint 4
Consulta `SPRINT4_GUIA.md` para instalación, funciones del carrito, filtro por fechas, datos de demostración y lista de evidencias. El panel de administración está en `http://127.0.0.1:8000/admin/`.
