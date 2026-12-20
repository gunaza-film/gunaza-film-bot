import os
import json
import uuid
import time
import threading
import urllib.request
from http.server import HTTPServer, BaseHTTPRequestHandler
import email

# ==========================================
# CONFIGURATION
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

def tg_send_photo(chat_id, caption, reply_markup, filename, content_type, file_bytes):
    url = "https://" + "api.telegram.org/bot" + BOT_TOKEN + "/sendPhoto"
    boundary = "----WebKitFormBoundary" + uuid.uuid4().hex
    body = bytearray()

    fields = {
        "chat_id": str(chat_id),
        "caption": caption,
        "reply_markup": json.dumps(reply_markup)
    }
    for k, v in fields.items():
        body.extend(f"--{boundary}\r\n".encode("utf-8"))
        body.extend(f'Content-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode("utf-8"))

    body.extend(f"--{boundary}\r\n".encode("utf-8"))
    body.extend(f'Content-Disposition: form-data; name="photo"; filename="{filename}"\r\n'.encode("utf-8"))
    body.extend(f"Content-Type: {content_type}\r\n\r\n".encode("utf-8"))
    body.extend(file_bytes)
    body.extend(f"\r\n--{boundary}--\r\n".encode("utf-8"))

    req = urllib.request.Request(url, data=bytes(body), headers={
        "Content-Type": f"multipart/form-data; boundary={boundary}"
    })
    try:
        with urllib.request.urlopen(req) as res:
            return json.loads(res.read().decode("utf-8"))
    except Exception as e:
        print("Telegram Photo Error:", e)
        return {}
def poll_telegram():
    offset = 0
    print("🤖 Telegram Bot Polling Started...")
    while True:
        try:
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
                                tg_api("sendMessage", {
                                    "chat_id": int(cust_id),
                                    "text": f"❌ ይቕሬታ {order['full_name']}! ናይ ክፍሊት መረጋገጺኹም (Order ID: {order_id}) ኣይተቐበለን። በጃኹም ትኽክለኛ ስክሪንሾት ደጊምኩም ልኣኹ ወይ በዚ ደውሉልና፦ +251951413121 / +251966971275"
                                })
        except Exception as e:
            print("Polling error:", e)
            time.sleep(3)
class MiniAppHandler(BaseHTTPRequestHandler):
    def send_cors_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_cors_headers()
        self.end_headers()

    def do_GET(self):
        if self.path == "/api/availability":
            db = load_db()
            full_dates = [d for d, c in db["approved_counts"].items() if c >= 2] + db["blocked_dates"]
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_cors_headers()
            self.end_headers()
            self.wfile.write(json.dumps({"unavailable_dates": list(set(full_dates))}).encode("utf-8"))
        else:
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_cors_headers()
            self.end_headers()
            self.wfile.write(b"Gunaza Film Production Bot Server is Live!")

    def do_POST(self):
        if self.path in ["/api/submit_order", "/api/book"]:
            try:
                content_type = self.headers.get("Content-Type", "")
                content_length = int(self.headers.get("Content-Length", 0))
                raw_body = self.rfile.read(content_length)

                raw_email = f"Content-Type: {content_type}\r\n\r\n".encode("utf-8") + raw_body
                msg = email.message_from_bytes(raw_email)

                fields = {}
                file_bytes = b""
                filename = "receipt.jpg"
                file_ct = "image/jpeg"

                for part in msg.walk():
                    if part.get_content_maintype() == "multipart":
                        continue
                    name = part.get_param("name", header="Content-Disposition")
                    if part.get_filename():
                        filename = part.get_filename()
                        file_ct = part.get_content_type()
                        file_bytes = part.get_payload(decode=True)
                    elif name:
                        fields[name] = part.get_payload(decode=True).decode("utf-8", errors="ignore")

                order_id = "GF-" + uuid.uuid4().hex[:6].upper()
                cust_chat_id = fields.get("user_id") or fields.get("customer_chat_id", "")
                db = load_db()
                db["orders"][order_id] = {
                    "full_name": fields.get("full_name", ""),
                    "phone": fields.get("phone", ""),
                    "username": fields.get("username", ""),
                    "category": fields.get("category", ""),
                    "package_title": fields.get("package_title", ""),
                    "is_spiritual": fields.get("is_spiritual", ""),
                    "total_price": fields.get("total_price", ""),
                    "deposit_amount": fields.get("deposit_amount", ""),
                    "event_date": fields.get("event_date", ""),
                    "time_slot": fields.get("time_slot", ""),
                    "location": fields.get("location", ""),
                    "tx_id": fields.get("tx_id", ""),
                    "notes": fields.get("notes", ""),
                    "customer_chat_id": cust_chat_id,
                    "status": "pending"
                }
                save_db(db)

                caption = (
                    f"🎬 ሓድሽ ትእዛዝ (New Booking)!\n"
                    f"━━━━━━━━━━━━━━\n"
                    f"🆔 Order ID: {order_id}\n"
                    f"👤 ዓሚል: {fields.get('full_name')} ({fields.get('username', '')})\n"
                    f"📞 ስልኪ: {fields.get('phone')}\n"
                    f"📦 ፓኬጅ: {fields.get('category')} - {fields.get('package_title')}\n"
                    f"⛪ መንፈሳዊ ቅናሽ: {fields.get('is_spiritual', 'ኣይኮነን')}\n"
                    f"📅 ዕለት: {fields.get('event_date')} ({fields.get('time_slot')})\n"
                    f"📍 ቦታ: {fields.get('location')}\n"
                    f"💰 ጠቕላላ: {fields.get('total_price')} ETB | ቅድመ ክፍሊት: {fields.get('deposit_amount')} ETB\n"
                    f"🧾 Transaction ID: {fields.get('tx_id', 'የለን')}\n"
                    f"📝 መተሓሳሰቢ: {fields.get('notes', 'የለን')}"
                )
                kb = {
                    "inline_keyboard": [[
                        {"text": "✅ Approve Payment", "callback_data": f"approve_{order_id}"},
                        {"text": "❌ Reject", "callback_data": f"reject_{order_id}"}
                    ]]
                }

                if file_bytes:
                    tg_send_photo(ADMIN_CHAT_ID, caption, kb, filename, file_ct, file_bytes)
                else:
                    tg_api("sendMessage", {"chat_id": ADMIN_CHAT_ID, "text": caption, "reply_markup": kb})

                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_cors_headers()
                self.end_headers()
                self.wfile.write(json.dumps({"status": "ok", "order_id": order_id}).encode("utf-8"))
            except Exception as e:
                self.send_response(500)
                self.send_header("Content-Type", "application/json")
                self.send_cors_headers()
                self.end_headers()
                self.wfile.write(json.dumps({"status": "error", "message": str(e)}).encode("utf-8"))

if __name__ == "__main__":
    threading.Thread(target=poll_telegram, daemon=True).start()
    port = int(os.environ.get("PORT", 8080))
    print(f"🚀 Gunaza Film Production Server Running on Port {port}...")
    HTTPServer(("0.0.0.0", port), MiniAppHandler).serve_forever()
