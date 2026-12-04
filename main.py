import urllib.request
import json
import time
import os

TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")
CHAT_ID = "8837983672"

def send_msg(text):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    data = json.dumps({"chat_id": CHAT_ID, "text": text}).encode()
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    try:
        urllib.request.urlopen(req)
        print("Sent:", text)
    except Exception as e:
        print("Error:", e)

def get_price(symbol):
    url = f"https://api.binance.com/api/v3/ticker/price?symbol={symbol}"
    try:
        with urllib.request.urlopen(url) as r:
            data = json.loads(r.read())
            return float(data['price'])
    except Exception as e:
        print("Price error:", e)
        return None

coins = {
    "EURUSDT": {"name": "EUR/USD", "prices": [], "last": "", "last_time": 0},
    "PAXGUSDT": {"name": "GOLD", "prices": [], "last": "", "last_time": 0},
}

print("Cloud Bot Started...")
send_msg("☁️ CLOUD BOT IS LIVE - 24/7\nPairs: EUR/USD + GOLD\nTime: 5 MINUTES\nAmount: $1 ONLY")

while True:
    for symbol, data in coins.items():
        price = get_price(symbol)
        if not price:
            continue
        data["prices"].append(price)
        if len(data["prices"]) > 30:
            data["prices"].pop(0)
        print(f"{data['name']}: {price:.5f} - {len(data['prices'])}/30")
        if len(data["prices"]) == 30 and (time.time() - data["last_time"] > 300):
            short_avg = sum(data["prices"][-10:]) / 10
            long_avg = sum(data["prices"]) / 30
            coin = data["name"]
            diff = abs(short_avg - long_avg) / long_avg * 100
            if diff < 0.003:
                print(f"{coin} diff too small {diff:.4f}% - skip")
                continue
            if short_avg > long_avg and data["last"] != "UP":
                data["last"] = "UP"
                data["last_time"] = time.time()
                send_msg(f"🟢 SIGNAL - 5 MIN\n\nPair: {coin}\nTrade: ⬆️ CLICK UP (GREEN)\nTime: 5 MINUTES\nAmount: $1 ONLY")
            elif short_avg < long_avg and data["last"] != "DOWN":
                data["last"] = "DOWN"
                data["last_time"] = time.time()
                send_msg(f"🔴 SIGNAL - 5 MIN\n\nPair: {coin}\nTrade: ⬇️ CLICK DOWN (RED)\nTime: 5 MINUTES\nAmount: $1 ONLY")
    time.sleep(10)
