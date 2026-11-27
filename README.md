# STARLIGHT — Plataforma de conciertos

Proyecto escolar desarrollado con Django. Incluye catálogo público de conciertos, registro e inicio de sesión, compra simulada de boletos, dashboard administrativo y CRUD de conciertos.

## Requisitos
- Python 3.11 o superior
- Visual Studio Code (recomendado)
- Conexión a internet solo para cargar Google Fonts (el sistema funciona sin ellas)

## Instalación en Windows

1. Descomprime el ZIP.
2. Abre la carpeta `starlight_concerts` en Visual Studio Code.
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
