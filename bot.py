import requests
from bs4 import BeautifulSoup
import time
import sys

sys.stdout.reconfigure(encoding='utf-8')

CONTACT_NUMBER = "37333735"
TELEGRAM_TOKEN = "8778960915:AAHbal-N4vCwuvZvVMt-ZnHCnhAcMgmCvBM"
TELEGRAM_CHAT_ID = "8803804493"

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
    except Exception as e:
        print(f"❌ Send failed: {e}")

def main():
    print("🚀 OLX Bot started - Running 24/7")
    
    # رسالة ترحيبية فورية للتأكد من تشغيل السكربت الجديد
    send_to_telegram("🤖 تم تشغيل بوت المراقبة الجديد لـ (أولكس البحرين) بنجاح على Render وجاري فحص إعلانات البلايستيشن...")
    
    # روابط قسم أجهزة الألعاب وقسم البلايستيشن في أولكس البحرين
    urls = [
        "https://www.dubizzle.com.bh/ar/hobbies-items/games-gaming-consoles/gaming-consoles/",
        "https://www.dubizzle.com.bh/ar/hobbies-items/games-gaming-consoles/"
    ]
    
    # متصفح وهمي متقدم لتفادي حظر أولكس
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
        "Accept-Language": "ar,en-US;q=0.9,en;q=0.8",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8",
        "Referer": "https://www.google.com/"
    }
    
    while True:
        print(f"[{time.strftime('%H:%M:%S')}] Searching for new ads on OLX...")
        
        for base_url in urls:
            try:
                r = requests.get(base_url, headers=headers, timeout=15)
                print(f"🌍 Checking OLX: Status Code {r.status_code}")
                
                if r.status_code != 200:
                    print(f"⚠️ Cannot access OLX, status code: {r.status_code}")
                    continue
                
                soup = BeautifulSoup(r.text, "html.parser")
                
                # أولكس يعتمد على وسم li لعرض كروت الإعلانات
                cards = soup.find_all("li", class_=lambda x: x and ("aria-label" in str(x).lower() or "listing" in str(x).lower()))
                
                # إذا لم يجد الوسم بالأعلى، يجرب البحث عن كروت الإعلانات العامة داخل أولكس
                if not cards:
                    cards = soup.find_all("article")
                
                print(f"📦 Found {len(cards)} raw items on page.")
                
                for card in cards:
                    try:
                        # استخراج عنوان الإعلان
                        title_tag = card.find(["h2", "h3"]) or card.find(attrs={"data-testid": "title"})
                        title = title_tag.get_text(strip=True) if title_tag else ""
                        
                        if not title:
                            continue
                            
                        # استخراج السعر
                        price = "غير محدد"
                        price_tag = card.find(attrs={"data-testid": "price"}) or card.find(string=lambda t: t and any(c in t for c in ["د.ب", "BD", "دينار"]))
                        if price_tag:
                            price = price_tag.get_text(strip=True) if hasattr(price_tag, 'get_text') else price_tag.strip()
                        
                        # استخراج رابط الصورة
                        img = card.find("img")
                        img_url = None
                        if img:
                            img_url = img.get("data-src") or img.get("src") or img.get("srcset")
                            if img_url and img_url.startswith("//"):
                                img_url = "https:" + img_url
                        
                        # تصفية وفحص الكلمات المفتاحية للبلايستيشن والألعاب
                        keywords = ["ps5", "ps4", "playstation", "gaming", "بلايستيشن", "سوني", "sony"]
                        if any(k in title.lower() for k in keywords):
                            caption = f"🎮 <b>{title}</b>\n\n💰 السعر: {price}\n\n📱 واتساب: {CONTACT_NUMBER}\n\n#اولكس_البحرين #دوبيزل #ps5 #ps4 #gaming"
                            
                            print(f"🎯 Match Found: {title[:50]}...")
                            send_to_telegram(caption, img_url)
                            time.sleep(3)  # تفادي الضغط السريع على تليجرام
                            
                    except Exception as e:
                        print(f"Error inside item loop: {e}")
                        continue
            except Exception as e:
                print(f"Error fetching OLX URL: {e}")
        
        print("💤 Waiting 4 minutes for next OLX scan...")
        time.sleep(240)

if __name__ == "__main__":
    main()
