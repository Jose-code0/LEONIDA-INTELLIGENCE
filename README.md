# LEONIDA INTELLIGENCE

Dashboard académico de una página inspirado en Grand Theft Auto VI. Explora el catálogo comunitario de vehículos mediante datos JSON consultados en vivo. Curso BIS08 — Estructuras de Datos.

## Iniciar en Windows

Requiere Python 3.10 o superior (recomendado 3.11 o 3.12) y conexión a internet.

1. Descomprime el ZIP y abre esta carpeta en Visual Studio Code.
2. Ejecuta `INICIAR.bat` con doble clic, o abre una terminal en la carpeta y ejecuta:

```powershell
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

La aplicación abre `http://localhost:8501`. Pulsa **EXPLORAR DASHBOARD**. Para detenerla, Ctrl+C en la terminal.

## Fuente de los datos

- Nombre: GTA Town — GTA 6 Vehicles JSON API (comunitaria, no oficial).
- Endpoint GET: https://gtatown.com/creators/data/vehicles.json
- Documentación: https://gtatown.com/creators/data
- Atribución: Data: GTA Town, con enlaces a las fichas cuando la API los proporciona. No se redistribuye el JSON ni se guarda una copia de la base de datos en el repositorio.
- La aplicación realiza una petición HTTP real al ingresar y reutiliza el resultado durante cinco minutos. Actualizar datos invalida la caché y consulta de nuevo. No se usan datos de clases anteriores ni datos ficticios en el dashboard.

## Flujo ETLP

| Etapa | Implementación |
| --- | --- |
| Extract | `requests.get` con timeout, validación HTTP y JSON. |
| Transform | `pandas.json_normalize`, DataFrame, normalización de campos, valores faltantes, duplicados y revisión de esquema. |
| Load | Carga en memoria y caché de Streamlit; no se necesita una base de datos externa para este reto. |
| Present | Una app de una página con portada y dashboard alternados mediante estado de sesión, filtros, KPIs, dos gráficas Plotly, tabla y conclusión dinámica. |

La conclusión se calcula con los registros obtenidos y filtrados. Las cifras describen el catálogo de GTA Town, no una lista oficial exhaustiva. Los valores numéricos se muestran únicamente si están disponibles. Los registros marcados como spoilers quedan ocultos inicialmente.

## Música

Se incluye una pista ambiental original de sintetizador (`assets/ambiente.wav`), creada para este proyecto. Actívala desde el desplegable **Radio Leonida**. Se reproduce en bucle cuando el usuario pulsa Play. Si prefieres otra pista, coloca un MP3 con permiso de uso en `assets/musica.mp3`; tendrá prioridad. El audio puede reiniciarse o detenerse al cambiar de vista o cuando Streamlit vuelve a ejecutar la página; no se promete reproducción ininterrumpida. No se incluye música oficial de GTA VI.

## Pruebas

```bash
python -m unittest discover -s tests -v
```

Pruebas locales con respuestas sintéticas exclusivamente para verificar el código; nunca son una fuente de datos del dashboard. Para verificar la integración real, abre el dashboard con conexión a internet, pulsa Actualizar datos y revisa la sección Calidad de datos. Cambia los filtros y verifica ambas gráficas y la tabla. Si falla la petición o cambia el esquema, la app muestra un aviso y permite reintentar.

## Entrega y publicación

1. Inicia la aplicación y realiza una captura de pantalla con datos reales y filtros visibles. Guarda la captura como `captura.png` en el repositorio.
2. Crea un repositorio en GitHub (por ejemplo, `LEONIDA-INTELLIGENCE`) y sube el contenido de esta carpeta, incluidas `.streamlit`, `assets`, `app.py`, `data.py`, `requirements.txt` y este README. No subas `.venv`.
3. En https://share.streamlit.io/ inicia sesión, selecciona el repositorio y configura `app.py` como archivo principal. Despliega la aplicación y prueba el enlace desde una ventana privada.
4. Entrega el repositorio, nombre y URL de la API, captura y, opcionalmente, enlace público.

## Créditos y límites

Proyecto educativo no afiliado a Rockstar Games ni Take-Two. La imagen de Vice City fue aportada por el usuario y se conserva sin modificaciones; confirma el permiso para publicarla antes de subirla a un repositorio público (o sustitúyela por una imagen autorizada). La fuente de datos es GTA Town. El endpoint se verificó mediante documentación web, pero las pruebas HTTP desde el entorno de preparación estaban bloqueadas; se requiere comprobar la ejecución real en tu equipo. La aplicación no está publicada todavía.
