import requests
import time
import asyncio
import threading
from telegram import Bot, Update
from telegram.ext import Application, CommandHandler, ContextTypes
from datetime import datetime, timezone

# =============================================
# ⚙️  CONFIGURAÇÕES
# =============================================

TOKEN = "8710873795:AAEJckYZ3Dsoa5JgKywbxkhIDgNn3Wt8DaU"        
CHAT_ID = "753323649"    

ITENS_DESEJADOS = [
    "The Queen's Cloudcarriage",
    "Cursed Hazeboard",
    "Clix",
    "Sparx",
    "Travis Scott",
    "Mike Lowrey",
    "Nia",
    "Jill Valentine",
    "Nathan Drake",
    "Adonis Creed",
    "Nog Ops",
    "Lucas Sinclair",
    "Wrangler",
    "The Diamond",
    "Hattie Chirps",
    "Lara Croft (2000s)",
    "lara croft",
    "Desert Dawn Lyric",
    "Sarah Connor",
    "Michonne",
    "Dwight Schrute",
    "Leviathan Axe",
    "The All-Seeing Scythe",
    "Diamond Pony",
    "Krampus' Little Helper",
    "Drip Dropper",
    "Salvaged Chute"
]

HORARIO_VERIFICACAO = "23:00"  # Horário UTC

# =============================================

async def verificar_e_avisar():
    print("Buscando loja...")
    response = requests.get("https://fortnite-api.com/v2/shop", timeout=10)
    entries = response.json().get("data", {}).get("entries", [])

    itens_loja = []
    for entry in entries:
        if entry.get("bundle"):
            itens_loja.append({
                "nome": entry["bundle"]["name"],
                "preco": entry.get("finalPrice", 0),
                "imagem": entry["bundle"].get("image")
            })
        elif entry.get("items"):
            item = entry["items"][0]
            imagens = item.get("images", {})
            itens_loja.append({
                "nome": item["name"],
                "preco": entry.get("finalPrice", 0),
                "imagem": imagens.get("featured") or imagens.get("icon")
            })

    print(f"{len(itens_loja)} itens na loja hoje.")

    bot = Bot(token=TOKEN)
    encontrou = False

    for item in itens_loja:
        if item["nome"].lower() in [d.lower() for d in ITENS_DESEJADOS]:
            encontrou = True
            print(f"Item encontrado: {item['nome']}")
            mensagem = (
                f"🎮 <b>ITEM DESEJADO NA LOJA!</b>\n\n"
                f"🛍️ <b>{item['nome']}</b>\n"
                f"💰 {item['preco']:,} V-Bucks\n\n"
            )
            await bot.send_photo(chat_id=CHAT_ID, photo=item["imagem"], caption=mensagem, parse_mode="HTML")

    if not encontrou:
        print("Nenhum item desejado na loja hoje.")
        await bot.send_message(chat_id=CHAT_ID, text="✅ Verificação feita — nenhum item da sua lista está na loja hoje.")


async def cmd_status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    itens = "\n".join(f"• {item}" for item in ITENS_DESEJADOS)
    await update.message.reply_text(
        f"✅ <b>Bot online!</b>\n\n"
        f"⏰ Verificação diária às 20:00 (Argentina)\n\n"
        f"📋 <b>Itens monitorados:</b>\n{itens}",
        parse_mode="HTML"
    )


def loop_verificacao():
    while True:
        agora = datetime.now(timezone.utc).strftime("%H:%M")
        if agora == HORARIO_VERIFICACAO:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                loop.run_until_complete(verificar_e_avisar())
            finally:
                loop.close()
            time.sleep(61)
        time.sleep(10)


print(f"Bot rodando! Verificação diária às {HORARIO_VERIFICACAO} UTC.")

thread = threading.Thread(target=loop_verificacao, daemon=True)
thread.start()

app = Application.builder().token(TOKEN).build()
app.add_handler(CommandHandler("status", cmd_status))
app.run_polling()