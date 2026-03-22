# Steam Games Viewer

Aplicación de escritorio en Python para ver y gestionar tu biblioteca de Steam, con recomendaciones de juegos usando IA.

## Características

- **Biblioteca completa**: Ve tus juegos propios y los del grupo familiar (Steam Families)
- **Favoritos**: Clic derecho → Marcar favorito. Los favoritos se resaltan y se pueden filtrar
- **Buscador en tiempo real** y filtro para ocultar servidores/herramientas
- **Recomendador Gemini (IA)**: Analiza tus juegos más jugados y favoritos para recomendar 10 juegos con precio y motivo
- **Recomendador IGDB**: Usa la base de datos de IGDB para recomendaciones basadas en tu perfil de géneros real
- **Copiar / Guardar TXT**: Exporta tu lista

## Instalación

```bash
pip install requests python-dotenv google-generativeai
python juegos.py
```

## Configuración

Las claves se guardan con el botón **Guardar Keys** directamente desde la app. También puedes editarlas en `.env`:

```env
STEAM_ACCESS_TOKEN=...
GEMINI_API_KEY=...
IGDB_CLIENT_ID=...
IGDB_CLIENT_SECRET=...
```

### Obtener credenciales

| Servicio | Dónde |
|---|---|
| **Steam Token** | F12 en steam → Network → busca `access_token` en cualquier petición |
| **Gemini API Key** | [aistudio.google.com](https://aistudio.google.com) → Create API Key (gratis) |
| **IGDB (Twitch)** | [dev.twitch.tv/console](https://dev.twitch.tv/console) → Nueva App → OAuth redirect: `http://localhost` |

## Uso rápido

1. Pega tu Steam Token → **Cargar Juegos**
2. Clic derecho sobre un juego → recomendar similar o marcar favorito
3. Usa **Recomendar (Gemini)** o **Recomendar (IGDB)** para descubrir juegos nuevos
