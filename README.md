Catálogo Industrial Zarracina - Documentación Técnica
Descripción General
El Catálogo Industrial Zarracina es una aplicación desarrollada en PyQt6 diseñada para la gestión, filtrado y generación de catálogos comerciales (presentaciones PowerPoint) a partir de una base de datos maestra de productos.
Funcionalidades Principales
Gestión de Datos: Interfaz unificada para gestionar productos, familias, proveedores y denominaciones de origen.
Generación de Catálogos: Permite filtrar productos por múltiples criterios y generar presentaciones PowerPoint personalizadas con imágenes, precios y promociones.
Filtros Avanzados: Sistema de filtrado robusto mediante proveedores, familias, denominaciones y filtro territorial (Asturias/León).
Gestión de Precios: Módulo dedicado para la actualización eficiente de los precios de los productos.
Diseño Responsive: Interfaz optimizada recientemente para una mejor experiencia de usuario, incluyendo diálogos de selección en tres columnas para evitar el uso excesivo de scroll.
Estructura y Configuración
Componente
Descripción
scripts_PyQt6/
Contiene la lógica de la aplicación y los componentes de UI.
configuracion/
Gestiona las rutas y la conexión a la base de datos (gestion.db).
Rutas
Utiliza os.path para asegurar portabilidad entre equipos de desarrollo y producción.

Control de Versiones
El proyecto es gestionado mediante Git, con una estructura de ramas que separa el entorno de desarrollo del entorno de producción (main), asegurando una integración continua de nuevas mejoras y diseños.
