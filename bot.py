import asyncio
import json
import os
from telethon import TelegramClient, events, Button

# ==========================================
# ⚙️ SETTINGS
# ==========================================
API_ID = 30607540
API_HASH = "4301b2d032357094a4bc3901190d2087"
BOT_TOKEN = "8923448345:AAFoYF-NEV0FoYAa95bsOUoiUjduQAjbudI"
OWNER_ID = 6503338576

GROUPS_FILE = "ad_groups.json"
DATA_FILE = "ad_config.json"

client = TelegramClient("ad_bot_session", API_ID, API_HASH)

# ==========================================
# 📁 DATA MANAGEMENT
# ==========================================
def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            # KeyError မတက်စေရန် စစ်ဆေးခြင်း
            if "posts" not in data:
                data["posts"] = []
            if "current_index" not in data:
                data["current_index"] = 0
            return data
    return {
        "posts": [], 
        "interval_minutes": 60,
        "is_active": False,
        "current_index": 0
    }

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

def load_groups():
    if os.path.exists(GROUPS_FILE):
        with open(GROUPS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def save_groups(groups):
    with open(GROUPS_FILE, "w", encoding="utf-8") as f:
        json.dump(groups, f, ensure_ascii=False, indent=4)

def add_group(group_id, title):
    groups = load_groups()
    for g in groups:
        if g["id"] == group_id:
            g["title"] = title
            save_groups(groups)
            return False 
    groups.append({"id": group_id, "title": title})
    save_groups(groups)
    return True 

def remove_group(group_id):
    groups = load_groups()
    new_groups = [g for g in groups if g["id"] != group_id]
    if len(new_groups) < len(groups):
        save_groups(new_groups)
        return True
    return False

# ==========================================
# 🤖 BOT EVENTS & HANDLERS
# ==========================================
state = {}

@client.on(events.ChatAction)
async def chat_action_handler(event):
    if event.is_group or event.is_channel:
        chat = await event.get_chat()
        me = await client.get_me()
        
        # Bot ကို ဂရုထဲထည့်သည့်အခါ (သို့) ကိုယ်တိုင်ရောက်လာသည့်အခါ
        if event.user_added or event.user_joined:
            if event.added_by and event.added_by.id == me.id:
                pass
            is_new = add_group(chat.id, chat.title)
            if is_new:
                try:
                    await client.send_message(
                        OWNER_ID, 
                        f"📥 **ဘော့ကို ဂရုအသစ်ထည့်သွင်းပါပြီ!**\n\n"
                        f"🏷️ ဂရုအမည်: {chat.title}\n"
                        f"🆔 ဂရု ID: `{chat.id}`\n"
                        f"👥 စုစုပေါင်း ဂရုအရေအတွက်: {len(load_groups())} ခု"
                    )
                except:
                    pass

        # Bot ကို ဂရုထဲက ထုတ်ပယ်လိုက်သည့်အခါ (သို့) ထွက်သွားသည့်အခါ
        elif event.user_kicked or event.user_left:
            removed = remove_group(chat.id)
            if removed:
                try:
                    await client.send_message(
                        OWNER_ID, 
                        f"📤 **ဘော့ကို ဂရုတစ်ခုမှ ထုတ်ပယ်/ထွက်ခွာသွားပါပြီ!**\n\n"
                        f"🏷️ ဂရုအမည်: {chat.title}\n"
                        f"🆔 ဂရု ID: `{chat.id}`"
                    )
                except:
                    pass

@client.on(events.NewMessage(pattern="/start"))
async def start_handler(event):
    if event.sender_id != OWNER_ID:
        await event.reply("❌ သင်သည် ဒီ Bot ရဲ့ Owner မဟုတ်ပါ။")
        return

    data = load_data()
    groups = load_groups()
    status_str = "🟢 ပို့နေသည် (ON)" if data["is_active"] else "🔴 ရပ်ထားသည် (OFF)"
    total_posts = len(data["posts"])
    
    text = (
        "📢 **24-HOUR MULTI-POST AUTO AD BOT**\n\n"
        f"📌 **ကြော်ငြာအခြေအနေ:** {status_str}\n"
        f"📑 **စုစုပေါင်း သိမ်းထားသော Posts:** {total_posts} ခု\n"
        f"⏱️ **ပို့မည့် ကြားချိန်:** {data['interval_minutes']} မိနစ်\n"
        f"👥 **မှတ်တမ်းဝင်ထားသော ဂရုပေါင်း:** {len(groups)} ခု\n"
    )

    buttons = [
        [
            Button.inline("▶️ စတင်ရန် (ON)", b"turn_on"),
            Button.inline("⏹️ ရပ်တန့်ရန် (OFF)", b"turn_off")
        ],
        [
            Button.inline("➕ Post အသစ် ထည့်မည်", b"add_post"),
            Button.inline("📋 Posts များ ကြည့်ရန်/ဖျက်ရန်", b"list_posts")
        ],
        [
            Button.inline("⏱️ ကြားချိန် ပြင်မည်", b"edit_interval"),
            Button.inline("🚀 အခုချက်ချင်း ရှယ်မည်", b"send_now")
        ],
        [
            Button.inline("📋 ဂရုစာရင်း ကြည့်မည်", b"list_groups")
        ]
    ]
    await event.reply(text, buttons=buttons)

@client.on(events.CallbackQuery)
async def callback_handler(event):
    if event.sender_id != OWNER_ID:
        await event.answer("❌ ခွင့်ပြုချက်မရှိပါ။", alert=True)
        return

    data = load_data()
    action = event.data.decode()

    if action == "turn_on":
        if not data["posts"]:
            await event.answer("❌ ကျေးဇူးပြု၍ Post အရင်ထည့်ပါ။", alert=True)
            return
        data["is_active"] = True
        save_data(data)
        await event.answer("🟢 Auto Ad စတင်လိုက်ပါပြီ။", alert=True)
        await start_handler(event)

    elif action == "turn_off":
        data["is_active"] = False
        save_data(data)
        await event.answer("🔴 Auto Ad ရပ်လိုက်ပါပြီ။", alert=True)
        await start_handler(event)

    elif action == "add_post":
        state[OWNER_ID] = {"action": "WAITING_NEW_POST"}
        await event.reply(
            "📥 **Post အသစ် ထည့်သွင်းခြင်း**\n\n"
            "ပုံ (သို့) ဗီဒီယို (သို့) စာသား ကို Caption (စာသား) နဲ့တကွ ပို့ပေးပါ..."
        )

    elif action == "list_posts":
        posts = data["posts"]
        if not posts:
            await event.reply("❌ သိမ်းထားသော Post မရှိသေးပါ။")
            return
        
        msg = "📋 **သိမ်းထားသော Post များ:**\n\n"
        buttons = []
        for i, p in enumerate(posts, 1):
            media_info = f"[{p['media_type']}]" if p['media_type'] else "[စာသားသက်သက်]"
            preview = p['text'][:30] + "..." if len(p['text']) > 30 else p['text']
            msg += f"**Post {i}:** {media_info} {preview}\n"
            buttons.append([Button.inline(f"🗑️ Post {i} ဖျက်မည်", f"del_post_{i-1}".encode())])
        
        buttons.append([Button.inline("🔙 ပင်မမီနူးသို့", b"main_menu")])
        await event.reply(msg, buttons=buttons)

    elif action.startswith("del_post_"):
        idx = int(action.split("_")[2])
        if 0 <= idx < len(data["posts"]):
            removed_post = data["posts"].pop(idx)
            if removed_post.get("media_path") and os.path.exists(removed_post["media_path"]):
                try:
                    os.remove(removed_post["media_path"])
                except:
                    pass
            save_data(data)
            await event.answer(f"🗑️ Post {idx+1} ကို ဖျက်ပြီးပါပြီ။", alert=True)
            await start_handler(event)
        else:
            await event.answer("❌ ရှာမတွေ့ပါ။", alert=True)

    elif action == "edit_interval":
        state[OWNER_ID] = {"action": "WAITING_INTERVAL"}
        await event.reply("⏱️ ကြော်ငြာ ပို့လိုသော **မိနစ်** ပမာဏကို ရိုက်ထည့်ပါ (ဥပမာ - 60):")

    elif action == "send_now":
        if not data["posts"]:
            await event.answer("❌ ပို့ရန် Post မရှိပါ။", alert=True)
            return
        await event.answer("🚀 စတင်ပို့ဆောင်နေပါပြီ...", alert=True)
        await broadcast_ad()

    elif action == "list_groups":
        groups = load_groups()
        if not groups:
            await event.reply("❌ မည်သည့် ဂရုမှ မရှိသေးပါ။")
            return
        msg = f"📋 **ချိတ်ဆက်ထားသော ဂရုများ ({len(groups)} ခု):**\n\n"
        for i, g in enumerate(groups, 1):
            msg += f"{i}. {g['title']} (ID: `{g['id']}`)\n"
        await event.reply(msg)

    elif action == "main_menu":
        await start_handler(event)

@client.on(events.NewMessage)
async def input_listener(event):
    if event.sender_id != OWNER_ID or (event.text and event.text.startswith("/")):
        return

    current_state = state.get(OWNER_ID)
    if not current_state:
        return

    action = current_state.get("action")

    if action == "WAITING_NEW_POST":
        data = load_data()
        media_path = None
        media_type = None
        
        if event.photo or event.video:
            if not os.path.exists("downloads"):
                os.makedirs("downloads")
            media_path = await event.download_media(file="downloads/")
            media_type = "photo" if event.photo else "video"
        
        ad_text = event.raw_text if event.raw_text else ""

        new_post = {
            "text": ad_text,
            "media_type": media_type,
            "media_path": media_path
        }
        
        data["posts"].append(new_post)
        save_data(data)
        state[OWNER_ID] = None
        
        await event.reply(f"✅ **Post {len(data['posts'])}** အောင်မြင်စွာ သိမ်းဆည်းပြီးပါပြီ။ /start နှိပ်ပြီး စစ်ဆေးနိုင်ပါသည်။")

    elif action == "WAITING_INTERVAL":
        if event.text.isdigit():
            data = load_data()
            data["interval_minutes"] = int(event.text)
            save_data(data)
            state[OWNER_ID] = None
            await event.reply(f"✅ ကြော်ငြာကြားချိန်ကို {event.text} မိနစ် အဖြစ် သတ်မှတ်လိုက်ပါပြီ။")
        else:
            await event.reply("❌ ဂဏန်းသီးသန့်သာ ရိုက်ပေးပါ။")

# ==========================================
# 🔄 AUTOMATED BROADCAST TASK (Rotation)
# ==========================================
async def broadcast_ad():
    data = load_data()
    groups = load_groups()
    posts = data["posts"]
    
    if not groups or not posts:
        return

    current_index = data.get("current_index", 0)
    if current_index >= len(posts):
        current_index = 0
        
    post_to_send = posts[current_index]
    
    ad_text = post_to_send["text"]
    media_path = post_to_send["media_path"]
    media_type = post_to_send["media_type"]

    for g in groups:
        try:
            if media_type and media_path and os.path.exists(media_path):
                await client.send_file(g["id"], media_path, caption=ad_text)
            else:
                await client.send_message(g["id"], ad_text)
            
            await asyncio.sleep(3)
        except Exception as e:
            print(f"⚠️ Failed to send to {g['title']}: {e}")

    data["current_index"] = (current_index + 1) % len(posts)
    save_data(data)

async def auto_ad_loop():
    while True:
        try:
            data = load_data()
            if data["is_active"] and data["posts"]:
                print("🚀 Auto Ad စတင် ပို့ဆောင်နေပါသည်...")
                await broadcast_ad()
                interval = data["interval_minutes"] * 60
                await asyncio.sleep(interval)
            else:
                await asyncio.sleep(10)
        except asyncio.CancelledError:
            break
        except Exception as e:
            await asyncio.sleep(10)

# ==========================================
# 🚀 MAIN
# ==========================================
async def main():
    print("🤖 AUTO AD BOT STARTING...")
    await client.start(bot_token=BOT_TOKEN)
    print("✅ BOT CONNECTED SUCCESSFULLY!")
    
    loop_task = asyncio.create_task(auto_ad_loop())
    try:
        await client.run_until_disconnected()
    finally:
        loop_task.cancel()
        try:
            await loop_task
        except asyncio.CancelledError:
            pass

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n🛑 Bot ကို ပိတ်လိုက်ပါပြီ။")
  
