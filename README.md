# Steam Games & Family Sharing Viewer

Una sencilla aplicación gráfica en Python (utilizando `tkinter`) que permite descargar y visualizar tus juegos propios y los juegos compartidos por tu grupo familiar (Steam Families).

## Características principales
- Interfaz gráfica limpia y ordenada.
- Descarga de forma asíncrona la extensa base de datos oficial de Steam (todos los juegos y sus nombres) para cruzar los datos en castellano.
- Compara tu librería personal con la librería del Grupo Familiar y distingue cuáles son "Propios" y cuáles "Familiar/Compartido".
- **Botón Copiar Lista** que envía el resultado al portapapeles listo para pegar en Excel u otro editor.
- Carga tu `access_token` de manera segura usando variables locales (`.env`), para que nunca quede escrito directamente en el código del programa.

## Requisitos Previos
Necesitarás tener **Python** instalado en tu ordenador y la librería `requests` para gestionar las peticiones web, así como `python-dotenv` para las variables locales.

Para instalar las bibliotecas necesarias, ejecuta:
```bash
pip install requests python-dotenv
```

## Configuración del Entorno (.env)
Este programa usa archivos de entorno para proteger los tokens. 

1. Abre o crea un archivo en esta misma carpeta llamado `.env`.
2. Añade la variable `STEAM_ACCESS_TOKEN` con tu token real. Debería verse así:
```
STEAM_ACCESS_TOKEN=eyAidHlwI...
STEAM_FAMILY_ID=0
```

> **¿Cómo consigo mi Token Web?**
> Inicia sesión en [Steam](https://store.steampowered.com/), abre las Herramientas para Desarrolladores (`F12`), ve a la pestaña **Network** (Red) y busca cualquier petición (por ejemplo, a `IStoreService`). En los Headers o URL de dicha petición, encontrarás un `access_token` válido.

## Uso
Una vez configurado todo esto, simplemente ejecuta el programa:

```bash
python juegos.py
```
*(Si no te funciona, en Windows a veces el comando exacto que invoca a python es `py juegos.py`)*

Al abrirse la ventanita, haz clic en **Cargar Juegos**, ¡espera un par de segundos y disfruta de tu listado completo!
