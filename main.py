import asyncio
import random
import os
from pyrogram import Client, filters
from pyrogram.errors import FloodWait

API_ID = int(os.getenv("API_ID"))
API_HASH = os.getenv("API_HASH")
BOT_TOKEN = os.getenv("BOT_TOKEN")

ALLOWED_USERS = [int(x) for x in os.getenv("ALLOWED_USERS").split(",")]
TARGET_GROUPS = [int(x) for x in os.getenv("TARGET_GROUPS").split(",")]
LOG_CHAT_ID = int(os.getenv("LOG_CHAT_ID"))

app = Client(
    "forwarder",
    api_id=API_ID,
    api_hash=API_HASH,
    bot_token=BOT_TOKEN
)

message_to_forward = None
forwarding_active = False


@app.on_message(filters.private & filters.user(ALLOWED_USERS))
async def commands(client, msg):
    global message_to_forward, forwarding_active

    if msg.text == "/start_forward":
        forwarding_active = True
        await msg.reply("✅ Forwarding Started!")
        asyncio.create_task(start_forwarding())
        return

    if msg.text == "/stop_forward":
        forwarding_active = False
        await msg.reply("🛑 Forwarding Stopped!")
        return

    # Save message user sends
    message_to_forward = msg
    await msg.reply("💾 Message Saved!\nSend /start_forward to begin forwarding.")


async def start_forwarding():
    global forwarding_active, message_to_forward

    if message_to_forward is None:
        return

    for group in TARGET_GROUPS:
        if not forwarding_active:
            break

        try:
            # Copy message to group
            sent_msg = await message_to_forward.copy(group)

            # Send log info
            await app.send_message(
                LOG_CHAT_ID,
                f"🔗 **Forwarded to:** `{group}`"
            )

        except FloodWait as e:
            await asyncio.sleep(e.value)

        except Exception as e:
            print("Error:", e)

        # Random delay 60–120 seconds
        delay = random.randint(60, 120)
        await asyncio.sleep(delay)


print("🔥 Bot Running on Railway...")
app.run()
