# Steam Games & Family Sharing Viewer

Una sencilla aplicación gráfica en Python (utilizando `tkinter`) que permite descargar y visualizar tus juegos propios y los juegos compartidos por tu grupo familiar (Steam Families).

## Características principales
- Interfaz gráfica limpia y ordenada.
- Descarga de forma asíncrona la extensa base de datos oficial de Steam.
- Compara tu librería personal con la librería del Grupo Familiar.
- **Buscador en tiempo real** y ocultamiento de servidores/basura de Steam.
- **✨ Recomendador con IA (Gemini)**: Pulsa un botón, la app analiza tus juegos cargados, y le pregunta a la IA de Google Gemini por recomendaciones de nuevos juegazos basados en tus gustos cooperativos, de terror o acción.
- **Botón Copiar y Guardar a TXT** para exportar tu lista.
- Carga tus tokens de manera segura usando variables locales (`.env`).

## Requisitos Previos
Necesitarás tener **Python** instalado en tu ordenador y las siguientes librerías:
```bash
pip install requests python-dotenv google-generativeai
```

## Configuración del Entorno (.env)
Este programa usa archivos de entorno para proteger los tokens. 

1. Abre o crea un archivo en esta misma carpeta llamado `.env`.
2. Añade las siguientes variables:
```
STEAM_ACCESS_TOKEN=tu_token_de_steam
GEMINI_API_KEY=tu_api_key_de_gemini
```

> **¿Cómo consigo mi Clave de Gemini?**
> Entra en [Google AI Studio](https://aistudio.google.com/), inicia sesión con tu cuenta de Google y dale a "Create API Key". Es 100% gratuita. Pégala en tu archivo `.env`.

> **¿Cómo consigo mi Token Web?**
> Inicia sesión en [Steam](https://store.steampowered.com/), abre las Herramientas para Desarrolladores (`F12`), ve a la pestaña **Network** (Red) y busca cualquier petición (por ejemplo, a `IStoreService`). En los Headers o URL de dicha petición, encontrarás un `access_token` válido.

## Uso
Una vez configurado todo esto, simplemente ejecuta el programa:

```bash
python juegos.py
```
*(Si no te funciona, en Windows a veces el comando exacto que invoca a python es `py juegos.py`)*

Al abrirse la ventanita, haz clic en **Cargar Juegos**, ¡espera un par de segundos y disfruta de tu listado completo!
