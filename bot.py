import os
import json
import uuid
import time
import threading
import urllib.request
from http.server import HTTPServer, BaseHTTPRequestHandler
import email

# ==========================================
# CONFIGURATION (ነዞም ሰለስተ ቀይሮም)
# ==========================================
BOT_TOKEN = "8874777674:AAEtebOeqCVpnIz2syqD4PGfI_scCX8Qut8"
ADMIN_CHAT_ID = 7555975676
url_part1 = "https://gunaza-film"
url_part2 = ".github.io/gunaza-film-bot/"
WEBAPP_URL = url_part1 + url_part2
DB_FILE = "bookings_db.json"

def load_db():
    if not os.path.exists(DB_FILE):
        return {"orders": {}, "approved_counts": {}, "blocked_dates": []}
    with open(DB_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_db(data):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

def tg_api(method, payload):
    url = "https://" + "api.telegram.org/bot" + BOT_TOKEN + "/" + method
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req) as res:
            return json.loads(res.read().decode("utf-8"))
    except Exception as e:
        print("Telegram API Error:", e)
        return {}

def tg_send_photo(chat_id, photo_bytes, caption, reply_markup):
    boundary = "----WebKitFormBoundary7MA4YWxkTrZu0gW"
    url = "https://" + "api.telegram.org/bot" + BOT_TOKEN + "/sendPhoto"
    
    body = []
    fields = {
        "chat_id": str(chat_id),
        "caption": caption,
        "reply_markup": json.dumps(reply_markup)
    }
    for k, v in fields.items():
        body.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode("utf-8"))
    
    body.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"photo\"; filename=\"receipt.jpg\"\r\nContent-Type: image/jpeg\r\n\r\n".encode("utf-8"))
    body.append(photo_bytes)
    body.append(f"\r\n--{boundary}--\r\n".encode("utf-8"))
    
    req = urllib.request.Request(url, data=b"".join(body), headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
    try:
        with urllib.request.urlopen(req) as res:
            print("Photo Sent Successfully!")
            return json.loads(res.read().decode("utf-8"))
    except Exception as e:
        print("Photo Send Error:", e)
        return {}


def poll_telegram():
    offset = 0
    print("🤖 Telegram Bot Polling Started...")
    while True:
        res = tg_api("getUpdates", {"offset": offset, "timeout": 20})
        for update in res.get("result", []):
            offset = update["update_id"] + 1
            
            if "message" in update:
                msg = update["message"]
                chat_id = msg["chat"]["id"]
                text = msg.get("text", "")
                
                if text.startswith("/start"):
                    tg_api("sendMessage", {
                        "chat_id": chat_id,
                        "text": "እንቋዕ ናብ **ጉናዛ ፊልም ፕሮዳክሽን (Gunaza Film Production)** ብደሓን መጻእኩም! 🎥\n\nፓኬጃትና ንምርኣይን ዕለት ንምሓዝን ነቲ ኣብ ታሕቲ ዘሎ መልጎም ጠውቑ፦",
                        "parse_mode": "Markdown",
                        "reply_markup": {
                            "inline_keyboard": [[{"text": "🎬 ጉናዛ ፊልም ፕሮዳክሽን ክፈት (Open App)", "web_app": {"url": WEBAPP_URL}}]]
                        }
                    })
                elif text.startswith("/block") and chat_id == ADMIN_CHAT_ID:
                    parts = text.split()
                    if len(parts) > 1:
                        d = parts[1].strip()
                        db = load_db()
                        if d not in db["blocked_dates"]:
                            db["blocked_dates"].append(d)
                            save_db(db)
                        tg_api("sendMessage", {"chat_id": chat_id, "text": f"🔒 ዕለት {d} ተዓጽዩ ኣሎ።"})
                elif text.startswith("/unblock") and chat_id == ADMIN_CHAT_ID:
                    parts = text.split()
                    if len(parts) > 1:
                        d = parts[1].strip()
                        db = load_db()
                        if d in db["blocked_dates"]:
                            db["blocked_dates"].remove(d)
                            save_db(db)
                        tg_api("sendMessage", {"chat_id": chat_id, "text": f"🔓 ዕለት {d} ተኸፊቱ ኣሎ።"})
            elif "callback_query" in update:
                cq = update["callback_query"]
                tg_api("answerCallbackQuery", {"callback_query_id": cq["id"]})
                action, order_id = cq["data"].split("_", 1)
                db = load_db()
                order = db["orders"].get(order_id)
                if not order:
                    continue
                
                event_date = order["e            elif "callback_query" in update:
                cq = update["callback_query"]
                tg_api("answerCallbackQuery", {"callback_query_id": cq["id"]})
                action, order_id = cq["data"].split("_", 1)
                db = load_db()
                order = db["orders"].get(order_id)
                if order:
                    msg_id = cq["message"]["message_id"]
                    old_cap = cq["message"].get("caption", "")
                    event_date = order["event_date"]
                    cust_id = str(order.get("customer_chat_id", ""))
                    if action == "approve":
                        cnt = db["approved_counts"].get(event_date, 0)
                        if cnt >= 2:
                            tg_api("sendMessage", {"chat_id": ADMIN_CHAT_ID, "text": f"⚠️ ዕለት {event_date} ድሮ 2 ትእዛዝ ተታሒዙ እዩ!"})
                            continue
                        order["status"] = "approved"
                        db["approved_counts"][event_date] = cnt + 1
                        save_db(db)
                        tg_api("editMessageCaption", {
                            "chat_id": ADMIN_CHAT_ID,
                            "message_id": msg_id,
                            "caption": old_cap + f"\n\n✅ APPROVED ({db['approved_counts'][event_date]}/2)"
                        })
                        if cust_id.isdigit():
                            receipt = (
                                f"🎉 እንቋዕ ደስ በለኩም {order['full_name']}!\n\n"
                                f"✅ ተቐቢሉዎ ኣሎ፡ ዕለት ተታሒዙልኩም ኣሎ!\n"
                                f"━━━━━━━━━━━━━━\n"
                                f"🆔 Order ID: {order_id}\n"
                                f"📦 ፓኬጅ: {order['category']} - {order['package_title']}\n"
                                f"📅 ዕለት: {event_date} ({order['time_slot']})\n"
                                f"📍 ቦታ: {order['location']}\n"
                                f"💰 ጠቕላላ ዋጋ: {order['total_price']} ETB\n"
                                f"💵 ዝተኸፍለ: {order['deposit_amount']} ETB\n"
                                f"━━━━━━━━━━━━━━\n"
                                f"ስለ ዝመረፁና ኣዚና ኢና ነመስግን!\n"
                                f"🎬 ጉናዛ ፊልም ፕሮዳክሽን\n"
                                f"📞 +251951413121 / +251966971275"
                            )
                            tg_api("sendMessage", {"chat_id": int(cust_id), "text": receipt})
                    elif action == "reject":
                        order["status"] = "rejected"
                        save_db(db)
                        tg_api("editMessageCaption", {
                            "chat_id": ADMIN_CHAT_ID,
                            "message_id": msg_id,
                            "caption": old_cap + "\n\n❌ REJECTED (ተነጺጉ)"
                        })
                        if cust_id.isdigit():
                            tg_api("sendMessage", {"chat_id": int(cust_id), "text": f"❌ ይቕሬታ {order['full_name']}! ናይ ክፍሊት መረጋገጺኹም (Order ID: {order_id}) ኣይተቐበለን። በጃኹም ትኽክለኛ ስክሪንሾት ደጊምኩም ልኣኹ ወይ በዚ ደውሉልና፦ +251951413121 / +251966971275"})
        time.sleep(1)


class MiniAppHandler(BaseHTTPRequestHandler):
    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "*")

    def do_OPTIONS(self):
        self.send_response(200)
        self._cors()
        self.end_headers()

    def do_GET(self):
        if self.path == "/api/availability":
            db = load_db()
            full = [d for d, c in db["approved_counts"].items() if c >= 2]
            unavail = list(set(full + db["blocked_dates"]))
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self._cors()
            self.end_headers()
            self.wfile.write(json.dumps({"unavailable_dates": unavail}).encode("utf-8"))

    def do_POST(self):
        if self.path == "/api/submit_order":
            content_type = self.headers.get("Content-Type", "")
            length = int(self.headers.get("Content-Length", 0))
            raw_body = self.rfile.read(length)
            
            msg = email.message_from_bytes(b"Content-Type: " + content_type.encode() + b"\r\n\r\n" + raw_body)
            fields = {}
            image_bytes = None
            
            for part in msg.walk():
                disp = part.get("Content-Disposition", "")
                if "name=" in disp:
                    name = disp.split('name="')[1].split('"')[0]
                    if name == "receipt":
                        image_bytes = part.get_payload(decode=True)
                    else:
                        fields[name] = part.get_payload(decode=True).decode("utf-8", errors="ignore")

            db = load_db()
            event_date = fields.get("event_date", "")
            if event_date in db["blocked_dates"] or db["approved_counts"].get(event_date, 0) >= 2:
                self.send_response(400)
                self._cors()
                self.end_headers()
                self.wfile.write(json.dumps({"status": "error", "message": "እዛ ዕለት ተታሒዛ እያ!"}).encode("utf-8"))
                return

            order_id = str(uuid.uuid4())[:8].upper()
            fields["status"] = "pending"
            db["orders"][order_id] = fields
            save_db(db)

            caption = (
                f"🆕 **ሓድሽ ትእዛዝ (#{order_id})**\n"
                f"👤 ሽም: {fields.get('full_name')} ({fields.get('username')})\n"
                f"📞 ስልኪ: `{fields.get('phone')}`\n"
                f"🎬 ፓኬጅ: {fields.get('category')} - {fields.get('package_title')}\n"
                f"⛪ 25% ቅናሽ: {fields.get('is_spiritual')}\n"
                f"💰 ጠቕላላ ዋጋ: {fields.get('total_price')} ETB\n"
                f"💵 ቅድመ-ክፍሊት: {fields.get('deposit_amount')} ETB\n"
                f"📅 ዕለት: {event_date} ({fields.get('time_slot')})\n"
                f"📍 ቦታ: {fields.get('location')}\n"
                f"🧾 Tx ID: `{fields.get('tx_id')}`\n"
                f"📝 ርኢቶ: {fields.get('notes') or 'የለን'}"
            )
            kb = {"inline_keyboard": [[{"text": "✅ Approve Payment", "callback_data": f"approve_{order_id}"}, {"text": "❌ Reject", "callback_data": f"reject_{order_id}"}]]}
            if image_bytes:
                res = tg_send_photo(ADMIN_CHAT_ID, image_bytes, caption, kb)
                if not res.get("ok"):
                    tg_api("sendMessage", {"chat_id": ADMIN_CHAT_ID, "text": caption, "reply_markup": kb})
            else:
                tg_api("sendMessage", {"chat_id": ADMIN_CHAT_ID, "text": caption, "reply_markup": kb})

            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self._cors()
            self.end_headers()
            self.wfile.write(json.dumps({"status": "ok", "order_id": order_id}).encode("utf-8"))

if __name__ == "__main__":
    threading.Thread(target=poll_telegram, daemon=True).start()
    print("🚀 Gunaza Film Production Server Running on Port 8080...")
    HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 8080))), MiniAppHandler).serve_forever()

