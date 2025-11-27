Tecnologías Utilizadas

    Lenguaje: Python 3.10

    Procesamiento de Imagen: OpenCV

    Malla Facial y Geometría: Google MediaPipe

    Reconocimiento Facial: Face Recognition (Dlib)

    Base de Datos: SQLite3

    Interfaz y Dashboard: Streamlit, Pandas y Plotly

    Instalación y Configuración

*************************************************************************

Siga los siguientes pasos para desplegar el proyecto en un entorno local:

    Clonar el repositorio: Descargue los archivos del proyecto en su directorio local.

    Configuración del Entorno Virtual (Recomendado): Es aconsejable utilizar un entorno virtual para aislar las dependencias.
    Bash

python -m venv venv

    Windows: .\venv\Scripts\activate

    Linux/Mac: source venv/bin/activate

Instalación de Dependencias: Ejecute el siguiente comando para instalar las librerías necesarias con las versiones compatibles.
Bash

    pip install -r requirements.txt

    Configuración de la Base de Datos de Imágenes:

        El sistema buscará una carpeta llamada alumnos_db en la raíz del proyecto.

        Coloque las fotografías de los estudiantes dentro de dicha carpeta.

        Nomenclatura: El nombre del archivo debe corresponder al nombre del estudiante (ejemplo: Juan_Perez.jpg). El sistema admite formatos .jpg, .png y .jpeg.

Guía de Uso

1. Ejecución del Sistema de Monitoreo

Este script inicia la captura de video, realiza el procesamiento de imágenes y registra los datos en la base de datos tesis.db.
Bash

python prueba_camara.py

    El sistema realizará una validación y conversión automática de las imágenes de entrenamiento al iniciar.

    Para finalizar la ejecución, presione la tecla 'q' con la ventana de video activa.

2. Ejecución del Panel de Control (Dashboard)

Para visualizar los datos recolectados, ejecute el servidor de Streamlit en una nueva terminal.
Bash

streamlit run dashboard.py

Esto abrirá automáticamente una pestaña en su navegador predeterminado con las estadísticas de asistencia y comportamiento.

Estructura del Proyecto

    prueba_camara.py: Módulo principal de visión artificial, detección y lógica de negocio.

    dashboard.py: Módulo de interfaz gráfica web para visualización de datos.

    alumnos_db/: Directorio de almacenamiento para las imágenes de referencia.

    tesis.db: Archivo de base de datos SQLite (generado automáticamente).

    requirements.txt: Archivo de especificación de dependencias.