import cv2
import face_recognition
import os
import numpy as np

CARPETA_FOTOS = 'alumnos_db'

print("\n" + "="*40)
print("INICIANDO DIAGNÓSTICO DE FOTOS")
print("="*40)

# 1. Verificar si existe la carpeta
if not os.path.exists(CARPETA_FOTOS):
    print(f"❌ ERROR CRÍTICO: La carpeta '{CARPETA_FOTOS}' NO EXISTE.")
    print("   -> Por favor crea una carpeta llamada 'alumnos_db' junto a este archivo.")
    exit()
else:
    print(f"La carpeta '{CARPETA_FOTOS}' existe.")

# 2. Listar archivos
archivos = os.listdir(CARPETA_FOTOS)
print(f"Archivos encontrados en la carpeta: {len(archivos)}")
print("-" * 40)

if len(archivos) == 0:
    print("LA CARPETA ESTÁ VACÍA. Pon tus fotos ahí.")
    exit()

# 3. Analizar cada archivo uno por uno
conteo_exitos = 0

for archivo in archivos:
    ruta_completa = os.path.join(CARPETA_FOTOS, archivo)
    print(f"\n Analizando: {archivo}")

    # Chequeo de extensión
    if not archivo.lower().endswith((".jpg", ".png", ".jpeg")):
        print("[SKIP] No es una imagen válida (debe ser .jpg o .png)")
        continue

    # Intentar leer con OpenCV
    img = cv2.imread(ruta_completa)
    if img is None:
        print("   ❌ [ERROR] OpenCV no pudo abrir el archivo. ¿Está dañado?")
        continue
    else:
        h, w, _ = img.shape
        print(f"Leída correctamente. Tamaño: {w}x{h}")

    # Intentar detectar caras
    try:
        # Convertir a RGB y limpiar memoria
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        img_rgb = np.ascontiguousarray(img_rgb, dtype=np.uint8)
        
        # Buscar caras
        locs = face_recognition.face_locations(img_rgb)
        
        if len(locs) == 0:
            print("   ⚠️ [PROBLEMA] La IA NO detecta ninguna cara en esta foto.")
            print("      -> Consejo: Usa una foto con buena luz, de frente y sin lentes oscuros.")
        else:
            print(f"[ÉXITO] Se detectó 1 cara. (Ubicación: {locs[0]})")
            
            # Intentar generar el código de identidad
            encodings = face_recognition.face_encodings(img_rgb, locs)
            if len(encodings) > 0:
                print("[ÉXITO] Identidad matemática generada.")
                conteo_exitos += 1
    except Exception as e:
        print(f"   ❌ [ERROR LIBRERÍA] Falló al procesar: {e}")

print("\n" + "="*40)
print(f"RESUMEN FINAL: {conteo_exitos} fotos listas para usar de {len(archivos)} archivos.")
print("="*40)

if conteo_exitos == 0:
    print("CONCLUSIÓN: El sistema no funcionará porque no tiene caras válidas.")
else:
    print("CONCLUSIÓN: ¡Todo parece bien! Vuelve a ejecutar el programa principal.")