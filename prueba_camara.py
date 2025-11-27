import cv2
import mediapipe as mp
import face_recognition
import os
import numpy as np
import math
import time
import sqlite3
from datetime import datetime

# ==========================================
#      CONFIGURACIÓN GENERAL
# ==========================================
CARPETA_FOTOS = 'alumnos_db'
MAX_ALUMNOS = 5           
SKIP_FRAMES_NOMBRE = 30   
FRAMES_CALIBRACION = 50   
ALERTA_FRAMES = 90
FACTOR_SUAVIZADO = 0.4

# Configuración de Base de Datos
ARCHIVO_DB = "tesis.db"
TIEMPO_ENTRE_REGISTROS = 2.0 # Guardar datos cada 2 segundos (para no saturar)

OJOS_INDICES = {
    'izquierdo': [362, 385, 387, 263, 373, 380],
    'derecho':   [33,  160, 158, 133, 153, 144]
}

# ==========================================
#   PASO 0: GESTIÓN DE BASE DE DATOS (CORREGIDO)
# ==========================================
def iniciar_bd():
    conn = sqlite3.connect(ARCHIVO_DB)
    cursor = conn.cursor()
    # Creamos una tabla si no existe
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS registros (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            alumno TEXT,
            estado TEXT,
            ear REAL,
            ratio REAL, 
            fecha DATE,
            hora TIME
        )
    ''')
    conn.commit()
    conn.close()
    print("BASE DE DATOS CONECTADA.")

def guardar_dato(alumno, estado, ear, ratio):
    try:
        conn = sqlite3.connect(ARCHIVO_DB)
        cursor = conn.cursor()
        ahora = datetime.now()
        fecha = ahora.strftime("%Y-%m-%d")
        hora = ahora.strftime("%H:%M:%S")
        
        cursor.execute('''
            INSERT INTO registros (alumno, estado, ear, ratio, fecha, hora)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (alumno, estado, ear, ratio, fecha, hora))
        
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Error guardando BD: {e}")

# ==========================================
#   PASO 1: CARGA DE FOTOS
# ==========================================
print("\n" + "="*40)
print("CARGANDO SISTEMA CON BD...")
print("="*40)

# Iniciamos la BD
iniciar_bd()

nombres_conocidos = []
codigos_faciales = []

if not os.path.exists(CARPETA_FOTOS):
    os.makedirs(CARPETA_FOTOS)

archivos = os.listdir(CARPETA_FOTOS)
for archivo in archivos:
    if archivo.lower().endswith((".jpg", ".png", ".jpeg")):
        ruta = os.path.join(CARPETA_FOTOS, archivo)
        img_cv = cv2.imread(ruta, cv2.IMREAD_COLOR)
        if img_cv is None: continue
        img_rgb = cv2.cvtColor(img_cv, cv2.COLOR_BGR2RGB)
        img_rgb = np.ascontiguousarray(img_rgb, dtype=np.uint8)
        try:
            encodings = face_recognition.face_encodings(img_rgb)
            if len(encodings) > 0:
                codigos_faciales.append(encodings[0])
                nombre_limpio = os.path.splitext(archivo)[0].split('_')[0]
                nombres_conocidos.append(nombre_limpio)
                print(f"   ✅ {nombre_limpio}")
        except: pass
print(f"SISTEMA LISTO: {len(nombres_conocidos)} alumnos.")

# ==========================================
#      FUNCIONES MATEMÁTICAS
# ==========================================
def calcular_ear(landmarks, indices, w, h):
    puntos = [(int(landmarks[i].x * w), int(landmarks[i].y * h)) for i in indices]
    def dist(p1, p2): return math.sqrt((p2[0]-p1[0])**2 + (p2[1]-p1[1])**2)
    return (dist(puntos[1], puntos[5]) + dist(puntos[2], puntos[4])) / (2.0 * dist(puntos[0], puntos[3]))

def obtener_ratio_mirada(landmarks, w, h):
    nariz_x = landmarks[1].x * w
    rostro_izq_x = landmarks[234].x * w
    rostro_der_x = landmarks[454].x * w
    dist_izq = nariz_x - rostro_izq_x
    dist_der = rostro_der_x - nariz_x
    if dist_der == 0: dist_der = 0.001
    return dist_izq / dist_der

def obtener_coordenadas_caja(landmarks, w, h):
    x_coords = [int(l.x * w) for l in landmarks]
    y_coords = [int(l.y * h) for l in landmarks]
    padding = 10
    x1 = max(0, min(x_coords) - padding)
    y1 = max(0, min(y_coords) - padding)
    x2 = min(w, max(x_coords) + padding)
    y2 = min(h, max(y_coords) + padding)
    return x1, y1, x2, y2

# ==========================================
#      BUCLE PRINCIPAL
# ==========================================
mp_face_mesh = mp.solutions.face_mesh
cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

fase_calibracion = True
buffer_calibracion = []
referencia_pizarra = 0.0
umbral_sueno = 0.0
frame_count = 0

memoria_rostros = [] 
coords_suavizadas = {}

# Diccionario para controlar cuándo fue la última vez que guardamos datos de cada alumno
ultimo_registro_tiempo = {} 

with mp_face_mesh.FaceMesh(max_num_faces=MAX_ALUMNOS, refine_landmarks=True) as face_mesh:
    
    print("GRABANDO DATOS...")

    while True:
        ret, frame = cap.read()
        if not ret: break
        
        frame_count += 1
        h, w, _ = frame.shape
        frame_flip = cv2.flip(frame, 1)
        rgb_frame = cv2.cvtColor(frame_flip, cv2.COLOR_BGR2RGB)
        
        results = face_mesh.process(rgb_frame)

        # 1. RECONOCIMIENTO
        if frame_count % SKIP_FRAMES_NOMBRE == 0:
            try:
                small_frame = cv2.resize(frame_flip, (0, 0), fx=0.20, fy=0.20)
                small_rgb = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
                small_rgb = np.ascontiguousarray(small_rgb, dtype=np.uint8)

                face_locs = face_recognition.face_locations(small_rgb)
                face_encs = face_recognition.face_encodings(small_rgb, face_locs)
                
                nuevas_identidades = []
                for pos, encoding in zip(face_locs, face_encs):
                    top, right, bottom, left = pos
                    top *= 5; right *= 5; bottom *= 5; left *= 5
                    cx, cy = (left + right) // 2, (top + bottom) // 2
                    
                    matches = face_recognition.compare_faces(codigos_faciales, encoding)
                    name = "Desconocido"
                    dists = face_recognition.face_distance(codigos_faciales, encoding)
                    
                    if len(dists) > 0:
                        best_match = np.argmin(dists)
                        if dists[best_match] < 0.6:
                            name = nombres_conocidos[best_match]
                    
                    if name != "Desconocido":
                        nuevas_identidades.append({'nombre': name, 'centro': (cx, cy)})
                
                if len(nuevas_identidades) > 0:
                    memoria_rostros = nuevas_identidades
            except: pass 

        # 2. PROCESAMIENTO
        if results.multi_face_landmarks:
            for i, face_landmarks in enumerate(results.multi_face_landmarks):
                
                # Coordenadas y Suavizado
                raw_x1, raw_y1, raw_x2, raw_y2 = obtener_coordenadas_caja(face_landmarks.landmark, w, h)
                if i not in coords_suavizadas:
                    coords_suavizadas[i] = [raw_x1, raw_y1, raw_x2, raw_y2]
                else:
                    prev = coords_suavizadas[i]
                    new_x1 = int(raw_x1 * FACTOR_SUAVIZADO + prev[0] * (1 - FACTOR_SUAVIZADO))
                    new_y1 = int(raw_y1 * FACTOR_SUAVIZADO + prev[1] * (1 - FACTOR_SUAVIZADO))
                    new_x2 = int(raw_x2 * FACTOR_SUAVIZADO + prev[2] * (1 - FACTOR_SUAVIZADO))
                    new_y2 = int(raw_y2 * FACTOR_SUAVIZADO + prev[3] * (1 - FACTOR_SUAVIZADO))
                    coords_suavizadas[i] = [new_x1, new_y1, new_x2, new_y2]

                x1, y1, x2, y2 = coords_suavizadas[i]
                cx_actual, cy_actual = (x1 + x2) // 2, (y1 + y2) // 2

                # Rastreo Nombre
                mi_nombre = "Desconocido"
                for persona in memoria_rostros:
                    px, py = persona['centro']
                    dist = math.sqrt((cx_actual - px)**2 + (cy_actual - py)**2)
                    if dist < 100:
                        mi_nombre = persona['nombre']
                        persona['centro'] = (cx_actual, cy_actual) 
                        break

                # Estado
                ratio = obtener_ratio_mirada(face_landmarks.landmark, w, h)
                ear_izq = calcular_ear(face_landmarks.landmark, OJOS_INDICES['izquierdo'], w, h)
                ear_der = calcular_ear(face_landmarks.landmark, OJOS_INDICES['derecho'], w, h)
                ear = (ear_izq + ear_der) / 2.0

                color_bg = (50, 50, 50)
                estado = "..."
                
                if fase_calibracion:
                    color_bg = (0, 200, 200)
                    estado = f"CALIBRANDO {len(buffer_calibracion)}%"
                    if i == 0: 
                        buffer_calibracion.append({'r': ratio, 'e': ear})
                        if len(buffer_calibracion) >= FRAMES_CALIBRACION:
                            referencia_pizarra = np.mean([d['r'] for d in buffer_calibracion])
                            umbral_sueno = np.mean([d['e'] for d in buffer_calibracion]) * 0.75
                            fase_calibracion = False
                else:
                    distraccion = abs(ratio - referencia_pizarra) > 0.6
                    
                    if not hasattr(face_mesh, "contadores_sueno"): face_mesh.contadores_sueno = {}
                    if i not in face_mesh.contadores_sueno: face_mesh.contadores_sueno[i] = 0
                    
                    if ear < umbral_sueno:
                        face_mesh.contadores_sueno[i] += 1
                    else:
                        face_mesh.contadores_sueno[i] = 0
                    
                    es_sueno_real = face_mesh.contadores_sueno[i] > ALERTA_FRAMES
                    
                    if es_sueno_real:
                        color_bg = (0, 0, 200)
                        estado = "DURMIENDO"
                    elif distraccion:
                        color_bg = (0, 140, 255)
                        estado = "DISTRAIDO"
                    else:
                        color_bg = (0, 150, 0)
                        estado = "ATENTO"

                    # ---------------------------------------------
                    # GUARDAR EN BASE DE DATOS (CADA X SEGUNDOS)
                    # ---------------------------------------------
                    if mi_nombre != "Desconocido":
                        tiempo_actual = time.time()
                        # Si es la primera vez o ya pasó el tiempo de espera...
                        if mi_nombre not in ultimo_registro_tiempo or (tiempo_actual - ultimo_registro_tiempo[mi_nombre]) > TIEMPO_ENTRE_REGISTROS:
                            
                            # Escribimos en BD
                            guardar_dato(mi_nombre, estado, ear, ratio)
                            
                            # Actualizamos el reloj
                            ultimo_registro_tiempo[mi_nombre] = tiempo_actual
                            
                            # Indicador visual discreto de "Guardando" (punto blanco en la esquina de la caja)
                            cv2.circle(frame_flip, (x2-5, y1+5), 3, (255, 255, 255), -1)

                # Dibujo UI
                cv2.rectangle(frame_flip, (x1, y1), (x2, y2), color_bg, 2)
                cv2.rectangle(frame_flip, (x1, y2), (x2, y2 + 50), color_bg, -1)
                cv2.putText(frame_flip, mi_nombre, (x1 + 5, y2 + 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
                cv2.putText(frame_flip, estado, (x1 + 5, y2 + 42), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (220, 220, 220), 1)

        cv2.imshow('TESIS FINAL - CON BD', frame_flip)
        if cv2.waitKey(1) == ord('q'):
            break

cap.release()
cv2.destroyAllWindows()