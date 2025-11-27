import cv2
import os

CARPETA = 'alumnos_db'

print(f"INICIANDO REPARACIÓN DE FOTOS EN '{CARPETA}'...")

if not os.path.exists(CARPETA):
    print("❌ No existe la carpeta.")
    exit()

archivos = os.listdir(CARPETA)
archivos_reparados = 0

for archivo in archivos:
    # Solo buscamos archivos que NO sean ya jpg
    if archivo.lower().endswith(".png"):
        ruta_vieja = os.path.join(CARPETA, archivo)
        
        # 1. Leemos la imagen con OpenCV (que soporta todo)
        img = cv2.imread(ruta_vieja)
        
        if img is not None:
            # 2. Creamos el nuevo nombre con .jpg
            nombre_sin_ext = os.path.splitext(archivo)[0]
            ruta_nueva = os.path.join(CARPETA, nombre_sin_ext + ".jpg")
            
            # 3. Guardamos como JPG (Esto elimina transparencia y corrige bits automáticamente)
            cv2.imwrite(ruta_nueva, img)
            
            # 4. Borramos el archivo PNG viejo y problemático
            os.remove(ruta_vieja)
            
            print(f"   ✅ Convertido: {archivo} -> {nombre_sin_ext}.jpg")
            archivos_reparados += 1
        else:
            print(f"   ❌ No se pudo leer: {archivo}")

print("-" * 30)
if archivos_reparados > 0:
    print(f"¡LISTO! Se repararon {archivos_reparados} fotos.")
    print("AHORA SÍ, EJECUTA TU SISTEMA PRINCIPAL (prueba_camara.py).")
else:
    print("No encontré archivos PNG para reparar. ¿Quizás ya son JPG?")