from sqlalchemy import inspect
from sqlalchemy.orm import ColumnProperty
from tabulate import tabulate
import re

class MotorTratamiento:
    def __init__(self, session):
        self.session = session
    #----------
    # 1. ALTAS
    # ---------

    def alta(self, modelo):
        print(f"\n{'='*40}")
        print(f" ALTA EN TABLA: {modelo.__tablename__.upper()}")
        print(f"{'='*40}") 
        
        mapper = inspect(modelo)
        datos_nuevos = {}

        for prop in mapper.attrs:
            # --- FILTRO CRÍTICO ---
            # Si no es una columna real (es decir, si es una relación), la saltamos
            if not isinstance(prop, ColumnProperty):
                continue
            
            # Ahora que sabemos que es una columna, accedemos a ella de forma segura
            columna = prop.columns[0]
            nombre_campo = prop.key

            # Saltamos IDs automáticos
            if columna.primary_key and columna.autoincrement == True:
                continue
            
            info_campo = columna.info or {}
            tipo_sql = columna.type
            es_nuleable = columna.nullable

            while True:
                prompt = f"-> {nombre_campo}"
                if es_nuleable:
                    prompt += " (opcional, ENTER para saltar)"
                
                # Gestión de menús de selección (como los filtros de Productos)
                if info_campo.get('tipo_control') == 'seleccion':
                    opciones = info_campo.get('opciones', {})
                    print(f"\nSeleccione para {nombre_campo}:")
                    for k, v in opciones.items():
                        print(f"  [{k}] {v}")
                    valor_raw = input("Elección: ").strip()
                else:
                    valor_raw = input(f"{prompt}: ").strip()

                # Gestión de campos vacíos
                if not valor_raw:
                    if es_nuleable:
                        datos_nuevos[nombre_campo] = None
                        break
                    else:
                        print("⚠️ Error: Este campo es obligatorio.")
                        continue

                # Conversión de tipos y validaciones
                try:
                    if info_campo.get('tipo_control') == 'seleccion':
                        if valor_raw in opciones:
                            valor_final = opciones[valor_raw]
                        else:
                            raise ValueError("Opción no válida.")
                    
                    elif info_campo.get('tipo_control') == 'url':
                        import re
                        if not re.match(r'^https?://', valor_raw):
                            raise ValueError("La URL debe empezar por http:// o https://")
                        valor_final = valor_raw
                    
                    else:
                        # Convierte a int, float o str según defina el modelo
                        tipo_python = tipo_sql.python_type
                        valor_final = tipo_python(valor_raw)

                    datos_nuevos[nombre_campo] = valor_final
                    break
                except ValueError as e:
                    print(f"❌ Error: {e}")

        # Guardado final en la base de datos
        try:
            nuevo_registro = modelo(**datos_nuevos)
            self.session.add(nuevo_registro)
            self.session.commit()
            print("\n✅ Guardado con éxito en el fichero.")
        except Exception as e:
            self.session.rollback()
            print(f"\n🔥 Error al guardar: {e}")


    # ------------
    # 2. CONSULTAS
    #-------------

    def listar(self, modelo):
        print(f"\n{'='*20} LISTADO DE {modelo.__tablename__.upper()} {'='*20}")
        
        # 1. Obtenemos todos los registros del fichero
        registros = self.session.query(modelo).all()
        
        if not registros:
            print("El fichero está vacío.")
            return

        # 2. Extraemos los nombres de las columnas para la cabecera
        cabeceras = [col.key for col in inspect(modelo).attrs]
        
        # 3. Formateamos los datos para la tabla
        datos_tabla = []
        for r in registros:
            # Creamos una lista con los valores de cada fila
            fila = [getattr(r, col) for col in cabeceras]
            datos_tabla.append(fila)
        
        # 4. Imprimimos la tabla con un formato limpio
        print(tabulate(datos_tabla, headers=cabeceras, tablefmt="grid"))
        print(f"Total: {len(registros)} registros.\n")

    # ------------
    # 3. BAJAS
    #-------------

    def baja(self, modelo):
        print(f"\n--- BAJA EN {modelo.__tablename__.upper()} ---")
        id_a_borrar = input("Introduce el CÓDIGO del registro a eliminar: ")
        
        # 1. Buscamos el registro
        registro = self.session.query(modelo).get(id_a_borrar)
        
        if registro:
            print(f"Registro encontrado: {registro}")
            confirmar = input("¿Estás seguro de borrarlo? (S/N): ").upper()
            if confirmar == 'S':
                self.session.delete(registro)
                self.session.commit()
                print("✅ Registro eliminado.")
        else:
            print("❌ No se encontró ningún registro con ese código.")
    
    # ------------
    # 3. MODIFICCIONES
    #-------------
    def modificacion(self, modelo):
        print(f"\n--- MODIFICACIÓN EN {modelo.__tablename__.upper()} ---")
        id_a_modificar = input("Introduce el CÓDIGO del registro a modificar: ")
        
        registro = self.session.query(modelo).get(id_a_modificar)
        
        if not registro:
            print("❌ Registro no encontrado.")
            return

        print(f"Modificando: {registro}")
        print("(Deja en blanco para mantener el valor actual)")

        mapper = inspect(modelo)
        for columna in mapper.attrs:
            nombre_campo = columna.key
            # No permitimos modificar la Clave Primaria (el código)
            if columna.expression.primary_key:
                continue

            valor_actual = getattr(registro, nombre_campo)
            nuevo_valor_raw = input(f"  {nombre_campo} [{valor_actual}]: ").strip()

            if nuevo_valor_raw: # Si el usuario escribió algo, intentamos actualizar
                try:
                    tipo_python = columna.expression.type.python_type
                    setattr(registro, nombre_campo, tipo_python(nuevo_valor_raw))
                except ValueError:
                    print(f"  ⚠️ Error de tipo, se mantiene el valor anterior.")

        self.session.commit()
        print("✅ Registro actualizado con éxito.")
