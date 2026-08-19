import os
import shutil
import subprocess
import sys

def limpiar_carpeta(ruta):
    """Elimina una carpeta y su contenido si existe."""
    if os.path.exists(ruta):
        print(f"[-] Eliminando residuos anteriores de: {ruta}...")
        shutil.rmtree(ruta)

def copiar_carpeta(origen, destino):
    """Copia una carpeta completa al destino de forma segura."""
    if os.path.exists(origen):
        print(f"[+] Copiando '{origen}' hacia '{destino}'...")
        shutil.copytree(origen, destino, dirs_exist_ok=True)
    else:
        print(f"[!] Advertencia: No se encontró la carpeta origen '{origen}'")

def main():
    print("=" * 60)
    print("   AUTOMATIZADOR EN PYTHON - COMPILACIÓN CATÁLOGO ZARRACINA")
    print("=" * 60)
    print()

    # 1. Definir rutas del proyecto
    raiz_proyecto = os.path.dirname(os.path.abspath(__file__))
    carpeta_build = os.path.join(raiz_proyecto, "build")
    carpeta_dist = os.path.join(raiz_proyecto, "dist")
    
    nombre_app = "CatalogoZarracina"
    destino_final = os.path.join(carpeta_dist, nombre_app)

    # 2. Limpiar compilaciones anteriores
    print("[1/4] Limpiando entorno...")
    limpiar_carpeta(carpeta_build)
    limpiar_carpeta(carpeta_dist)
    print("Entorno limpio.\n")

    # 3. Lanzar PyInstaller de forma segura a través de Python
    print("[2/4] Ejecutando PyInstaller...")
    # Usamos el mismo ejecutable de Python actual para evitar el bloqueo de Device Guard
    comando = [
        sys.executable, "-m", "PyInstaller",
        "--onedir",
        "--windowed",
        f"--name={nombre_app}",
        "main_dist.py"
    ]

    # Ejecutamos el comando y capturamos el resultado
    resultado = subprocess.run(comando, cwd=raiz_proyecto)

    # CORRECCIÓN AQUÍ: Comprobar si el archivo .exe realmente se ha creado
    archivo_exe = os.path.join(destino_final, f"{nombre_app}.exe")
    
    if resultado.returncode != 0 or not os.path.exists(archivo_exe):
        print("\n[ERROR] La compilación con PyInstaller ha fallado o el .exe no se generó.")
        print("Asegúrate de ejecutar este script con el Python que tiene instalado PyInstaller.")
        input("\nPresiona Intro para salir...")
        sys.exit(1)
    
    print("Compilación del .exe completada con éxito.\n")

    # 4. Copiar las carpetas abiertas y editables de forma automática
    print("[3/4] Moviendo carpetas externas al empaquetado...")
    
    # Carpetas que quieres que viajen abiertas al lado del .exe
    carpetas_a_copiar = ["configuracion", "imagenes"] # Añade "datos" o "salida" aquí si te hiciera falta
    
    for carpeta in carpetas_a_copiar:
        origen_dir = os.path.join(raiz_proyecto, carpeta)
        destino_dir = os.path.join(destino_final, carpeta)
        copiar_carpeta(origen_dir, destino_dir)

    # 5. Fin del proceso
    print("\n[4/4] ¡TODO EL PROCESO SE COMPLETÓ CORRECTAMENTE!")
    print(f"Tu aplicación lista para distribuir está en: {destino_final}")
    print()
    input("Presiona Intro para cerrar este asistente...")

if __name__ == "__main__":
    main()
