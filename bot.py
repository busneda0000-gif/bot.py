import requests
from bs4 import BeautifulSoup
import time
import sys

sys.stdout.reconfigure(encoding='utf-8')

CONTACT_NUMBER = "37333735"
TELEGRAM_TOKEN = "8778960915:AAHbal-N4vCwuvZvVMt-ZnHCnhAcMgmCvBM"
TELEGRAM_CHAT_ID = "37333735"

def send_to_telegram(caption, image_url=None):
    try:
        if image_url:
            url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendPhoto"
            img_data = requests.get(image_url, timeout=10).content
            files = {"photo": img_data}
            data = {"chat_id": TELEGRAM_CHAT_ID, "caption": caption, "parse_mode": "HTML"}
            requests.post(url, data=data, files=files)
        else:
            url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
            data = {"chat_id": TELEGRAM_CHAT_ID, "text": caption, "parse_mode": "HTML"}
            requests.post(url, data=data)
        print("✅ Sent to Telegram")
    except:
        print("❌ Send failed")

def main():
    print("🚀 Bot started - Running 24/7")
    
    while True:
        print(f"[{time.strftime('%H:%M:%S')}] Searching for new gaming ads...")
        
        urls = [
            "https://bh.opensooq.com/ar/gaming-consoles/consoles/o37359-playstation",
            "https://bh.opensooq.com/ar/gaming-consoles"
        ]
        
        for base_url in urls:
            try:
                r = requests.get(base_url, headers={"User-Agent": "Mozilla/5.0"}, timeout=15)
                soup = BeautifulSoup(r.text, "html.parser")
                
                cards = soup.find_all("div", class_=lambda x: x and any(w in str(x).lower() for w in ["listing", "card", "item"]))
                
                for card in cards:
                    try:
                        title_tag = card.find(["h2", "h3", "a"])
                        title = title_tag.get_text(strip=True) if title_tag else ""
                        
                        price = "غير محدد"
                        price_tag = card.find(string=lambda t: t and any(c in t for c in ["د.ب", "BD", "دينار"]))
                        if price_tag:
                            price = price_tag.strip()
                        
                        img = card.find("img")
                        img_url = img.get("data-src") or img.get("src") if img else None
                        
                        if title and any(k in title.lower() for k in ["ps5","ps4","playstation","gaming"]):
                            caption = f"""🎮 <b>{title}</b>

💰 السعر: {price}

📱 واتساب: {CONTACT_NUMBER}

#بلايستيشن_البحرين #ps5 #ps4 #gaming"""
                            
                            print(f"Found: {title[:50]}...")
                            send_to_telegram(caption, img_url)
                            time.sleep(3)
                    except:
                        continue
            except:
                pass
        
        time.sleep(240)  # 4 minutes

if __name__ == "__main__":
    main()