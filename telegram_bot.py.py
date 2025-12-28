import requests
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    ContextTypes,
    MessageHandler,
    filters
)

# =========================
# 🔐 CONFIGURACIÓN
# =========================
TELEGRAM_TOKEN = "8522228957:AAF7MVtDFOAzZM-1FIMdwpI3d8zHbsBgN3Q"
OWNER_ID = 7866133752  # 👈 TU ID DE TELEGRAM

# =========================
# 🔒 PERMISOS
# =========================
def autorizado(update: Update) -> bool:
    return update.effective_user.id == OWNER_ID

# =========================
# /start
# =========================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not autorizado(update):
        await update.message.reply_text("⛔ No tienes permiso para usar este bot.")
        return

    await update.message.reply_text(
        "🎵 *Bot de Música Privado (PRO)*\n\n"
        "Escribe el nombre de una canción.\n\n"
        "Ejemplo:\n"
        "Anuel China",
        parse_mode="Markdown"
    )

# =========================
# BUSCAR CANCIÓN
# =========================
async def buscar_cancion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not autorizado(update):
        await update.message.reply_text("⛔ No tienes permiso para usar este bot.")
        return

    query = update.message.text.strip()
    if len(query) < 2:
        return

    search_url = f"https://api.deezer.com/search?q={query}"
    data = requests.get(search_url).json()

    if not data.get("data"):
        await update.message.reply_text("❌ No se encontraron resultados.")
        return

    track = data["data"][0]

    # =========================
    # DATOS PRINCIPALES
    # =========================
    title = track["title"]
    artist = track["artist"]["name"]
    artist_id = track["artist"]["id"]
    album = track["album"]["title"]
    album_id = track["album"]["id"]
    link = track["link"]
    preview = track["preview"]
    cover = track["album"]["cover_xl"]
    duration = track["duration"]
    rank = track["rank"]
    explicit = "Sí" if track["explicit_lyrics"] else "No"
    isrc = track.get("isrc", "No disponible")

    minutes = duration // 60
    seconds = duration % 60

    # =========================
    # INFO EXTRA (ÁLBUM)
    # =========================
    album_info = requests.get(f"https://api.deezer.com/album/{album_id}").json()
    year = album_info.get("release_date", "No disponible")
    genre = (
        album_info.get("genres", {})
        .get("data", [{}])[0]
        .get("name", "No disponible")
    )

    # =========================
    # MENSAJE
    # =========================
    msg = (
        f"🎶 *{title}*\n"
        f"👤 *Artista:* {artist}\n"
        f"💿 *Álbum:* {album}\n"
        f"📅 *Año:* {year}\n"
        f"🎼 *Género:* {genre}\n"
        f"⏱️ *Duración:* {minutes}:{seconds:02d}\n"
        f"⭐ *Popularidad:* {rank}\n"
        f"🔞 *Explícita:* {explicit}\n"
        f"🆔 *ISRC:* `{isrc}`\n"
        f"🆔 *ID Artista:* `{artist_id}`\n"
        f"🆔 *ID Álbum:* `{album_id}`"
    )

    # =========================
    # BOTONES
    # =========================
    buttons = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("🎧 Deezer", url=link),
            InlineKeyboardButton(
                "🎵 Spotify",
                url=f"https://open.spotify.com/search/{title} {artist}"
            )
        ]
    ])

    # =========================
    # ENVIAR PORTADA
    # =========================
    await update.message.reply_photo(
        photo=cover,
        caption=msg,
        parse_mode="Markdown",
        reply_markup=buttons
    )

    # =========================
    # PREVIEW
    # =========================
    if preview:
        await update.message.reply_audio(
            audio=preview,
            caption="▶️ Preview oficial (30 segundos)"
        )
    else:
        await update.message.reply_text("⚠️ Esta canción no tiene preview.")

# =========================
# MAIN
# =========================
def main():
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()

    app.add_handler(MessageHandler(filters.COMMAND, start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, buscar_cancion))

    print("🔒🎵 Bot PRO privado encendido...")
    app.run_polling()

if __name__ == "__main__":
    main()
