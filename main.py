# main.py
import asyncio
import re
import html
from datetime import datetime, UTC
import requests
from bs4 import BeautifulSoup
from aiogram import Bot, Dispatcher, types, F
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties

import config
import db

# init db
db.init_db()

# aiogram bot
bot = Bot(token=config.BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()

# requests session
session = requests.Session()

# worker control
_worker_task = None
_worker_running = False

# =========================================================
# Logic don shiga da karɓar token
# =========================================================
def login_and_fetch_token():
    print("Ana ƙoƙarin shiga da karɓar sabon zaman/token...")
    try:
        r = session.get(config.LOGIN_URL, timeout=15)
        r.raise_for_status()

        soup = BeautifulSoup(r.text, 'html.parser')
        token_input = soup.find('input', {'name': '_token'})
        
        if not token_input or not token_input.get('value'):
            db.save_error("Shiga ya kasa: Ba a iya samun asalin CSRF token ba.")
            print("Shiga ya kasa: Ba a iya samun asalin CSRF token ba.")
            return False

        initial_csrf_token = token_input.get('value')
        
        login_data = {
            '_token': initial_csrf_token,
            'email': config.LOGIN_EMAIL,
            'password': config.LOGIN_PASSWORD,
            'g-recaptcha-response': '',
            'submit': 'login'
        }
        
        session.headers.update(config.HEADERS)

        r_login = session.post(config.LOGIN_URL, data=login_data, timeout=15, allow_redirects=False)

        if r_login.status_code == 302 and 'location' in r_login.headers and 'portal' in r_login.headers['location']:
            print("Shiga ya yi nasara! Yanzu za a karɓi sabon token daga shafin portal.")
            
            r_portal = session.get(r_login.headers['location'], timeout=15)
            r_portal.raise_for_status()
            
            soup_portal = BeautifulSoup(r_portal.text, 'html.parser')
            new_token_input = soup_portal.find('input', {'name': '_token'})
            
            if not new_token_input or not new_token_input.get('value'):
                db.save_error("Shiga ya yi nasara amma ba a iya samun sabon CSRF token ba.")
                print("Shiga ya yi nasara amma ba a iya samun sabon CSRF token ba.")
                return False

            config.CSRF_TOKEN = new_token_input.get('value')
            print("An sabunta cookie na zaman da CSRF token cikin nasara.")
            return True
        else:
            db.save_error(f"Buƙatar shiga ta POST ta kasa. Status code: {r_login.status_code}. Response: {r_login.text}")
            print(f"Buƙatar shiga ta POST ta kasa. Status code: {r_login.status_code}")
            return False

    except requests.exceptions.RequestException as e:
        db.save_error(f"Tsarin shiga ya kasa da wani kuskure: {e}")
        print(f"Tsarin shiga ya kasa da wani kuskure: {e}")
        return False

# masu taimakawa
def mask_number(num: str) -> str:
    s = num.strip()
    if len(s) <= (config.MASK_PREFIX_LEN + config.MASK_SUFFIX_LEN):
        return s
    return s[:config.MASK_PREFIX_LEN] + "****" + s[-config.MASK_SUFFIX_LEN:]

def detect_service(text: str) -> str:
    t = (text or "").lower()
    for k, v in config.SERVICES.items():
        if k in t:
            return v
    return "Service"

def detect_country(number: str, extra_text: str = "") -> str:
    s = number.lstrip("+")
    for prefix, flagname in config.COUNTRY_FLAGS.items():
        if s.startswith(prefix):
            return flagname
    txt = (extra_text or "").upper()
    if "PERU" in txt:
        return config.COUNTRY_FLAGS.get("51", "🇵🇪 Peru")
    if "BANGLADESH" in txt or "+880" in number:
        return config.COUNTRY_FLAGS.get("880", "🇧🇩 Bangladesh")
    return "🌍 Unknown"

def extract_otps(text: str):
    return re.findall(r"\b(\d{4,8})\b", text or "")
    
def get_country_name(panel_name: str) -> str:
    for prefix, name in config.COUNTRY_NAMES.items():
        if panel_name.upper().startswith(prefix.upper()):
            return name
    return "Unknown Country"

# parsing helpers
def parse_ranges(html_text: str):
    soup = BeautifulSoup(html_text, "html.parser")
    ranges = []
    for opt in soup.select("select#range option"):
        val = opt.get_text(strip=True)
        if val:
            ranges.append(val)
    if not ranges:
        for m in re.finditer(r"([A-Z][A-Z\s]{2,}\s+\d{2,6})", html_text):
            ranges.append(m.group(1).strip())
    return list(dict.fromkeys(ranges))

def parse_numbers(html_text: str):
    soup = BeautifulSoup(html_text, "html.parser")
    nums = []
    for tr in soup.select("table tr"):
        tds = [td.get_text(" ", strip=True) for td in tr.find_all("td")]
        for txt in tds:
            m = re.search(r"(\+?\d{6,15})", txt)
            if m:
                nums.append(m.group(1))
                break
    if not nums:
        for m in re.finditer(r"(\+?\d{6,15})", html_text):
            nums.append(m.group(1))
    return list(dict.fromkeys(nums))

def parse_messages_with_timestamps(html_text: str):
    soup = BeautifulSoup(html_text, "html.parser")
    msgs = []
    for tr in soup.select("table tbody tr"):
        tds = tr.find_all("td")
        if len(tds) >= 3:
            timestamp_str = tds[0].get_text(strip=True)
            full_msg = tds[2].get_text(strip=True)
            if timestamp_str and full_msg:
                try:
                    fetched_at = timestamp_str
                except ValueError:
                    fetched_at = datetime.now(UTC).strftime("%Y-%m-%d %H:%M:%S")

                msgs.append({"message": full_msg, "fetched_at": fetched_at})
    if not msgs:
        for m in re.finditer(r"([A-Za-z0-9\W]{10,500})", html_text):
            t = m.group(1).strip()
            if re.search(r"\d{4,8}", t):
                msgs.append({"message": t, "fetched_at": datetime.now(UTC).strftime("%Y-%m-%d %H:%M:%S")})
    return msgs

def get_service_panels():
    # This function is a new addition to fulfill the user's request.
    # It attempts to scrape the panel names for each service
    # from the main dashboard or a similar page.
    # NOTE: The actual scraping logic may need to be adjusted based on the real site structure.
    panels = {}
    try:
        r = session.get(config.DASHBOARD_URL, timeout=15)
        r.raise_for_status()
        soup = BeautifulSoup(r.text, 'html.parser')
        
        # A simple example, assuming panel names are listed under each service
        for card in soup.select('.service-card'):  # Assuming a CSS class for service cards
            service_name = card.select_one('.service-name').get_text(strip=True)
            panel_list = card.select('.panel-name')
            panels[service_name] = [p.get_text(strip=True) for p in panel_list]
            
    except requests.exceptions.RequestException as e:
        db.save_error(f"Failed to fetch panels: {e}")
        print(f"Failed to fetch panels: {e}")
    except Exception as e:
        db.save_error(f"Error parsing dashboard for panels: {e}")
        print(f"Error parsing dashboard for panels: {e}")

    return panels

# Tsarin tura saƙo na OTP
async def forward_otp_entry(e):
    num_display = mask_number(e["number"])
    
    full_msg_soup = BeautifulSoup(e.get('full_msg'), 'html.parser')
    cleaned_full_msg = full_msg_soup.get_text(strip=True)
    escaped_full_msg = html.escape(cleaned_full_msg)

    text = (
        f"<b>🔔 NEW OTP DETECTED</b> 🆕\n\n"
        f"<b>Time</b>: <code>{e.get('fetched_at')}</code>\n"
        f"<b>Country</b>: <code>{e.get('country')}</code>\n"
        f"<b>Service</b>: <code>{e.get('service')}</code>\n"
        f"<b>Number</b>: <code>{num_display}</code>\n"
        f"<b>OTP</b>: <code>{e.get('otp')}</code>\n\n"
        f"<b>Full Message</b>:\n"
        f"<blockquote>{escaped_full_msg}</blockquote>\n\n"
        "Powered by 0xTeam"
    )
    
    kb = types.InlineKeyboardMarkup(inline_keyboard=[
        [types.InlineKeyboardButton(text="Channel", url=config.CHANNEL_LINK),
         types.InlineKeyboardButton(text="Developer", url="https://t.me/BashOnChain")]
    ])
    
    try:
        await bot.send_message(config.GROUP_ID, text, reply_markup=kb)
        db.mark_otp_as_forwarded(e["number"], e["otp"]) # Mark as forwarded in the database
    except Exception as exc:
        db.save_error(f"Gabaɗayan saƙo ya kasa zuwa group: {exc}")
        try:
            await bot.send_message(config.ADMIN_ID, f"Gabaɗayan saƙo ya kasa: {exc}")
        except Exception:
            pass

# Tsarin tura saƙo na Panel
async def forward_panel_notification(service: str, panel_name: str):
    country = get_country_name(panel_name)
    vpn_suggestion = config.VPN_SUGGESTIONS.get(country, "Ba a samu shawara ba.")

    text = (
        f"<b>🔔 Sabon Panel ya bayyana</b> 🆕\n\n"
        f"<b>Service</b>: <code>{service}</code>\n"
        f"<b>Panel</b>: <code>{panel_name}</code>\n"
        f"<b>Kasa</b>: <code>{country}</code>\n\n"
        f"<b>Shawarar VPN</b>:\n<code>{vpn_suggestion}</code>"
    )
    
    try:
        await bot.send_message(config.ADMIN_ID, text)
        db.save_panel(service, panel_name)
    except Exception as exc:
        db.save_error(f"Tura sanarwar panel ya kasa: {exc}")

# worker
async def worker():
    db.set_status("online")
    await bot.send_message(config.ADMIN_ID, "✅ Worker ya fara aiki.")
    global _worker_running
    _worker_running = True
    while _worker_running:
        # Check for new panels first
        panels = get_service_panels()
        for service, panel_list in panels.items():
            for panel_name in panel_list:
                if not db.panel_exists(service, panel_name):
                    await forward_panel_notification(service, panel_name)

        # Now check for OTPs
        entries = fetch_once()
        for e in entries:
            if not db.otp_exists(e["number"], e["otp"]):
                db.save_otp(e["number"], e["otp"], e["full_msg"], e["service"], e["country"])
                await forward_otp_entry(e)
        
        await asyncio.sleep(config.FETCH_INTERVAL)
    db.set_status("offline")
    await bot.send_message(config.ADMIN_ID, "🛑 Worker ya daina aiki.")

def stop_worker_task():
    global _worker_running, _worker_task
    if not _worker_running:
        return
    _worker_running = False
    if _worker_task and not _worker_task.done():
        _worker_task.cancel()

# commands
@dp.message(F.text == "/start")
async def cmd_start(m: types.Message):
    if m.from_user.id != config.ADMIN_ID:
        await m.answer("⛔ Ba ka da izini.")
        return
    st = db.get_status()
    kb = types.InlineKeyboardMarkup(inline_keyboard=[
        [types.InlineKeyboardButton(text="▶️ Fara", callback_data="start_worker"),
         types.InlineKeyboardButton(text="⏸ Tsaya", callback_data="stop_worker")],
        [types.InlineKeyboardButton(text="🧹 Share DB", callback_data="clear_db"),
         types.InlineKeyboardButton(text="❗ Kurakurai", callback_data="show_errors")],
        [types.InlineKeyboardButton(text="🔄 Sake shiga", callback_data="relogin")]
    ])
    await m.answer(f"⚙️ <b>OTP Receiver</b>\nStatus: <b>{st}</b>\nStored OTPs: <b>{db.count_otps()}</b>", reply_markup=kb)

@dp.callback_query()
async def cb(q: types.CallbackQuery):
    if q.from_user.id != config.ADMIN_ID:
        await q.answer("⛔ Ba ka da izini", show_alert=True)
        return
    if q.data == "start_worker":
        global _worker_task, _worker_running
        if _worker_task is None or _worker_task.done():
            _worker_task = asyncio.create_task(worker())
            await q.message.answer("✅ Worker ya fara aiki.")
        else:
            await q.message.answer("ℹ️ Worker yana aiki tuni.")
        await q.answer()
    elif q.data == "stop_worker":
        stop_worker_task()
        await q.message.answer("🛑 Worker yana tsayawa...")
        await q.answer()
    elif q.data == "clear_db":
        db.clear_otps()
        db.clear_panels()
        await q.message.answer("🗑 OTP da Panel DB an share su.")
        await q.answer()
    elif q.data == "show_errors":
        rows = db.get_errors(10)
        if not rows:
            await q.message.answer("✅ Babu kurakurai da aka rubuta.")
        else:
            text = "\n\n".join([f"{r[1]} — {r[0]}" for r in rows])
            await q.message.answer(f"<b>Kurakurai na ƙarshe</b>:\n\n{text}")
        await q.answer()
    elif q.data == "relogin":
        if login_and_fetch_token():
            await q.message.answer("✅ Sake shiga na hannu ya yi nasara!")
        else:
            await q.message.answer("❌ Sake shiga na hannu ya kasa! Duba logs.")
        await q.answer()

@dp.message(F.text == "/on")
async def cmd_on(m: types.Message):
    if m.from_user.id != config.ADMIN_ID:
        await m.answer("⛔ Ba ka da izini.")
        return
    global _worker_task
    if _worker_task is None or _worker_task.done():
        _worker_task = asyncio.task(worker())
        await m.answer("✅ Worker ya fara aiki.")
    else:
        await m.answer("ℹ️ Worker yana aiki tuni.")

@dp.message(F.text == "/off")
async def cmd_off(m: types.Message):
    if m.from_user.id != config.ADMIN_ID:
        await m.answer("⛔ Ba ka da izini.")
        return
    stop_worker_task()
    await m.answer("🛑 Worker yana tsayawa...")

@dp.message(F.text == "/status")
async def cmd_status(m: types.Message):
    if m.from_user.id != config.ADMIN_ID:
        await m.answer("⛔ Ba ka da izini.")
        return
    status = "Online" if _worker_running else "Offline"
    await m.answer(f"📡 Status: <b>{status}</b>\n📥 OTPs da aka ajiye: <b>{db.count_otps()}</b>")

@dp.message(F.text == "/check")
async def cmd_check(m: types.Message):
    if m.from_user.id != config.ADMIN_ID:
        await m.answer("⛔ Ba ka da izini.")
        return
    status = "Online" if _worker_running else "Offline"
    await m.answer(f"📡 Status: <b>{status}</b>")

@dp.message(F.text == "/clear")
async def cmd_clear(m: types.Message):
    if m.from_user.id != config.ADMIN_ID:
        await m.answer("⛔ Ba ka da izini.")
        return
    db.clear_otps()
    db.clear_panels()
    await m.answer("🗑 OTP da Panel DB an share su.")

@dp.message(F.text == "/errors")
async def cmd_errors(m: types.Message):
    if m.from_user.id != config.ADMIN_ID:
        await m.answer("⛔ Ba ka da izini.")
        return
    rows = db.get_errors(20)
    if not rows:
        await m.answer("✅ Babu kurakurai da aka rubuta.")
    else:
        text = "\n\n".join([f"{r[1]} — {r[0]}" for r in rows])
        await m.answer(f"<b>Kurakurai na ƙarshe</b>:\n\n{text}")

async def on_startup():
    print("Ana ƙoƙarin shiga da karɓar sabon zaman/token a farkon aiki.")
    if login_and_fetch_token():
        print("Shiga na farko ya yi nasara.")
    else:
        print("Shiga na farko ya kasa. Bot bazai iya aiki yadda ya kamata ba.")
        db.save_error("Shiga na farko ya kasa. Bot bazai iya aiki yadda ya kamata ba.")

    if db.get_status() == "online":
        global _worker_task
        _worker_task = asyncio.create_task(worker())

if __name__ == "__main__":
    try:
        import logging
        logging.basicConfig(level=logging.INFO)
        dp.startup.register(on_startup)
        dp.run_polling(bot)
    except KeyboardInterrupt:
        print("Fita...")

