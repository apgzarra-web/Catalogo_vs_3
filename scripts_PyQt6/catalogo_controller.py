"""
catalogo_controller.py  (generar_catalogo)
------------------------------------------
Orquestador principal de la generación del catálogo PPTX.

Cambios respecto a la versión anterior:
  - Bug nombre_real corregido → usa nombre_hoja
  - Bloque proveedor duplicado extraído a _procesar_grupo_proveedor
  - Importación muerta CARPETA_LOGOS_PROVEEDORES eliminada
  - should_stop conectado correctamente
"""

import logging
from datetime import datetime
from types import SimpleNamespace

from scripts_PyQt6.MODULOS_1.cargar_imagenes_productos import cargar_imagenes_productos
from scripts_PyQt6.MODULOS_1.generar_formato_presentacion import generar_powerpoint_vertical
from scripts_PyQt6.MODULOS_1.crear_slide_titulo import crear_slide_titulo
from scripts_PyQt6.MODULOS_1.normalizacion_proveedor import obtener_proveedor_producto
from scripts_PyQt6.MODULOS_1.generar_slides_proveedor import generar_slides_proveedor
from scripts_PyQt6.MODULOS_1.generador_indice import añadir_boton_volver_indice, rellenar_indice_en_slide

logger = logging.getLogger(__name__)


def generar_catalogo(opciones, callback_log=None, callback_progreso=None, should_stop=None):
    try:
        # 1. Carga de datos inicial
        productos_filtrados = opciones.get("productos_filtrados", [])
        datos_proveedores   = opciones.get("datos_proveedores", {})
        ruta_imagenes       = opciones.get("ruta_imagenes", "")

        imagenes_disponibles = cargar_imagenes_productos(ruta_imagenes)

        # 2. Inicializar PPTX
        prs = generar_powerpoint_vertical()

        # 3. Portada
        if opciones.get("incluir_titulo", True):
            crear_slide_titulo(
                prs, "CATÁLOGO", "Industrial Zarracina, S.A.",
                datetime.now().strftime("%d/%m/%Y")
            )

        # 4. Slide índice vacía (se rellena al final)
        slide_indice = prs.slides.add_slide(prs.slide_layouts[6])

        # 5. Jerarquizar productos: hoja → familia_orden → proveedor → productos
        hojas_config = opciones.get("hojas_config", [])
        productos_jerarquizados = {}
        productos_sin_hoja = []

        for p in productos_filtrados:
            hoja_nombre    = p.get("hoja", "SIN ASIGNAR")
            prov           = obtener_proveedor_producto(p)
            familia_orden  = p.get("familia_orden", 999)

            if hoja_nombre == "SIN ASIGNAR":
                productos_sin_hoja.append(p)
            else:
                if hoja_nombre not in productos_jerarquizados:
                    productos_jerarquizados[hoja_nombre] = {}
                if familia_orden not in productos_jerarquizados[hoja_nombre]:
                    productos_jerarquizados[hoja_nombre][familia_orden] = {}
                productos_jerarquizados[hoja_nombre][familia_orden].setdefault(prov, []).append(p)

        mapa_navegacion = []

        # 6. Generar slides por hoja → familia (ordenada) → proveedor
        for hoja in hojas_config:
            if should_stop and should_stop():
                break

            nombre_hoja = hoja.nombre
            if nombre_hoja not in productos_jerarquizados:
                continue

            # Iterar familias ordenadas por su campo orden
            for familia_orden in sorted(productos_jerarquizados[nombre_hoja].keys()):
                proveedores_en_familia = productos_jerarquizados[nombre_hoja][familia_orden]

                for prov_id, lista_prod in proveedores_en_familia.items():
                    if should_stop and should_stop():
                        break

                    nombre_prov    = datos_proveedores.get(str(prov_id), {}).get("nombre", "DESCONOCIDO")
                    nombre_seccion = f"{nombre_hoja} — {nombre_prov}"

                    _procesar_grupo_proveedor(
                        prs, prov_id, lista_prod, datos_proveedores,
                        imagenes_disponibles, opciones, slide_indice,
                        nombre_seccion, mapa_navegacion
                    )

        # 7. Productos sin hoja asignada
        if productos_sin_hoja:
            orphans_by_prov = {}
            for p in productos_sin_hoja:
                prov = obtener_proveedor_producto(p)
                orphans_by_prov.setdefault(prov, []).append(p)

            for prov_id, lista_prod in orphans_by_prov.items():
                nombre_seccion = f"[!] PRODUCTOS SIN CATEGORÍA - {datos_proveedores.get(str(prov_id), {}).get('nombre', 'DESCONOCIDO')}"
                _procesar_grupo_proveedor(
                    prs, prov_id, lista_prod, datos_proveedores,
                    imagenes_disponibles, opciones, slide_indice,
                    nombre_seccion, mapa_navegacion
                )

        # 8. Rellenar índice y guardar
        if mapa_navegacion:
            rellenar_indice_en_slide(slide_indice, mapa_navegacion)

        prs.save(opciones["ruta_salida"])

        return {
            "ok":              True,
            "ruta_salida":     opciones["ruta_salida"],
            "slides_generadas": len(prs.slides),
            "productos_totales": len(productos_filtrados),
        }

    except Exception as e:
        import traceback
        logger.error("Error generando catálogo: %s", e)
        return {"ok": False, "error": str(e) + "\n" + traceback.format_exc()}


def _procesar_grupo_proveedor(prs, prov_id, lista_prod, datos_proveedores,
                               imagenes_disponibles, opciones, slide_indice,
                               nombre_seccion, mapa_navegacion):
    """
    Procesa un grupo de productos de un proveedor:
    genera sus slides, añade botones de navegación y actualiza el mapa.
    Reemplaza el bloque duplicado que existía en las secciones 5 y 6.
    """
    datos_prov = datos_proveedores.get(str(prov_id), {"nombre": "DESCONOCIDO", "logo": ""})
    prov_obj   = SimpleNamespace(**datos_prov)

    num_slides_antes = len(prs.slides)

    generar_slides_proveedor(
        prs, prov_id, prov_obj, lista_prod, imagenes_disponibles, opciones
    )

    if len(prs.slides) > num_slides_antes:
        for i in range(num_slides_antes, len(prs.slides)):
            añadir_boton_volver_indice(prs.slides[i], slide_indice)

        mapa_navegacion.append({
            "titulo":  nombre_seccion,
            "destino": prs.slides[num_slides_antes],
        })