# STARLIGHT — Sprint 4

## Funcionalidades implementadas
- Carrito persistente en SQLite, con relación uno a uno entre usuario y carrito.
- Artículos del carrito con concierto, cantidad y precio unitario guardado al agregarse.
- Restricción para impedir duplicados del mismo concierto en un carrito y validaciones de cantidad/precio.
- Agregar, actualizar y eliminar mediante formularios POST protegidos con CSRF.
- Validación de existencias y cálculo de subtotales y total desde Django.
- Acceso al carrito limitado al usuario autenticado y filtrado por propietario.
- Búsqueda de conciertos entre dos fechas, inclusive.
- Carteles CSS con identidades visuales distintas para cada artista.
- Interfaz del carrito y filtro de fechas con Bootstrap 5 y estilos propios.
- Administración de conciertos, carritos y artículos desde Django Admin.

## Instalación en Windows / VS Code
1. Descomprime el ZIP y abre la carpeta `Starlight-main`.
2. En la terminal crea un entorno virtual: `py -m venv venv`
3. Actívalo: `venv\Scripts\activate`
4. Instala dependencias: `pip install -r requirements.txt`
5. Aplica migraciones: `python manage.py migrate`
6. (Opcional) Carga datos de muestra: `python manage.py load_demo_concerts`
7. Crea administrador: `python manage.py createsuperuser`
8. Inicia: `python manage.py runserver`
9. Abre `http://127.0.0.1:8000/` y el panel `/admin/`.

## Datos de demostración
El comando `load_demo_concerts` agrega Los Nuevos Rebeldes, Remmy Valenzuela, Grupo Feroz, El Panter Bélico, Los Hijos de Barrón, Clase Personal, Perdidos de Sinaloa, Alfredo Olivas, El Komander, Cardenales de Nuevo León y Tercer Elemento si no hay ya un concierto para ese artista. **Fechas, sedes y precios son ficticios y editables; no representan anuncios ni presentaciones confirmadas.** Ariel Camacho no se agrega.

## Evidencias sugeridas para el documento
1. Portada institucional.
2. Descripción de las funciones.
3. `events/models.py` mostrando `Cart` y `CartItem`.
4. Django Admin mostrando modelos y registros.
5. Catálogo con varios carteles y estilos diferentes.
6. Filtro de fechas mostrando resultados del rango.
7. Agregar dos unidades del mismo concierto al carrito.
8. Actualizar cantidad y comprobar subtotal.
9. Eliminar un artículo y comprobar el total actualizado.
10. Dos cuentas distintas: comprobar que cada una ve solo su carrito.
11. Registros de `Cart` y `CartItem` en SQLite / Django Admin.
12. Conclusión del equipo.

## Pruebas
Ejecuta `python manage.py test events`. También conviene probar manualmente con dos cuentas diferentes y con un concierto sin existencias.

## Nota de publicación
El proyecto está preparado para desarrollo escolar (`DEBUG=True` y SQLite). Antes de desplegarlo públicamente se deben configurar `SECRET_KEY`, `DEBUG=False`, `ALLOWED_HOSTS`, HTTPS y una base de datos de producción.
