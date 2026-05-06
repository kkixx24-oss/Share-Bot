import requests
import asyncio
from telethon import TelegramClient

# --- Settings ---
API_ID = 33831862
API_HASH = '6c9969e9fc9c28d907341925207a20a3'
SOURCE = '@jk_max_073'
STATUS_URL = "https://raw.githubusercontent.com/kkixx24-oss/Check/main/status.txt"

async def main():
    try:
        res = requests.get(STATUS_URL, timeout=10)
        if res.text.strip().lower() != "active":
            print("Bot is disabled by owner.")
            return
    except: pass

    client = TelegramClient('user_session', API_ID, API_HASH)
    await client.start()
    print("--- Login Success! ---")

    groups = []
    async for d in client.iter_dialogs():
        if d.is_group or d.is_channel:
            groups.append(d.id)

    print(f"Total targets: {len(groups)}")

    while True:
        async for msg in client.iter_messages(SOURCE, limit=1):
            print(f"Sharing Post ID: {msg.id}")
            for g in groups:
                try: await client.forward_messages(g, msg)
                except: continue
            print("Done! Waiting 5 mins...")
            await asyncio.sleep(300)

if __name__ == '__main__':
    asyncio.run(main())

