import random
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from bs4 import BeautifulSoup
import pandas as pd
import re
import logging
from fake_useragent import UserAgent

# Selenium için ChromeDriver ayarları
service = Service('C:/Users/SEFA/Desktop/data_mining_proje/chromedriver/chromedriver-win64/chromedriver.exe')
options = webdriver.ChromeOptions()
ua = UserAgent()
options.add_argument('--headless')
options.add_argument(f"user-agent={ua.random}")


driver = webdriver.Chrome(service=service, options=options)

# Excel dosyasını okuma
file_path = 'C:/Users/SEFA/Desktop/data_mining_proje/86.xlsx'
excel_data = pd.read_excel(file_path)

#Firma isimlerinin ilk 20 tanesini al
firm_names = excel_data.iloc[:20, 0].tolist()

# Bilgileri kaydetmek için liste
data = []

# Telefon ve e-posta regex
phone_pattern = re.compile(r'''
    (?:(?:\+|00)\d{1,3})?   # Uluslararası alan kodu (örn. +90 veya 0090 opsiyonel)
    [\s.-]?                 # Ayraç (opsiyonel)
    \(?\d{2,4}\)?           # Alan kodu 2 ila 4 basamak arasında olabilir (parantezli veya parantezsiz)
    [\s.-]?                 # Ayraç (opsiyonel)
    \d{3,4}                 # Ana numara kısmının ilk 3-4 basamağı
    [\s.-]?                 # Ayraç (opsiyonel)
    \d{2,4}                 # Ana numara kısmının son 2-4 basamağı
''', re.VERBOSE)
email_pattern = re.compile(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}')


# Her bir firma için döngü
for firm in firm_names:
    try:
        print(f"{firm} için veri çekiliyor...")
        search_url = f"https://www.google.com/search?q={firm}+website"
        driver.get(search_url)
        time.sleep(random.uniform(5, 15))  # Arama sonuçlarının yüklenmesi için bekleme süresi artırıldı

        # İlk üç arama sonucunu dene
        results = driver.find_elements(By.CSS_SELECTOR, 'div.yuRUbf a')
        found = False
        for i in range(min(3, len(results))):
            results[i].click()
            time.sleep(random.uniform(5, 15))  # Sayfanın yüklenmesi için bekleme süresi

            soup = BeautifulSoup(driver.page_source, 'html.parser')

            # Telefon ve e-posta bulma
            phone = None
            email = None

            # "tel:" ve "mailto:" önekli bağlantılara bakma
            for link in soup.find_all('a', href=True):
                if not phone and 'tel:' in link['href']:
                    phone = link['href'].split('tel:')[1].strip()
                if not email and 'mailto:' in link['href']:
                    email = link['href'].split('mailto:')[1].strip()

            # Eğer hala telefon veya e-posta bulunamadıysa tüm metni tarayarak arama
            if not phone:
                phone_match = phone_pattern.search(soup.get_text())
                phone = phone_match.group() if phone_match else "Bulunamadı"
            if not email:
                email_match = email_pattern.search(soup.get_text())
                email = email_match.group() if email_match else "Bulunamadı"

            # Bilgi bulunduğunda kaydet
            data.append({
                "Firma": firm,
                "Website": driver.current_url,
                "Telefon": phone,
                "E-posta": email
            })
            found = True

            driver.back()  # Geri dönerek bir sonraki arama sonucuna geç

            if found:  # Bilgi bulunduysa diğer sonuçları arama
                break

        if not found:
            data.append({
                "Firma": firm,
                "Website": "Bulunamadı",
                "Telefon": "Bulunamadı",
                "E-posta": "Bulunamadı"
            })

    except Exception as e:
        logging.error(f"{firm} için hata: {e}, atlanıyor.")
        data.append({

            "Firma": firm,
            "Website": "Hata oluştu",
            "Telefon": "Hata",
            "E-posta": "Hata"
        })
        continue

# Tüm veriyi Excel dosyasına kaydet
df = pd.DataFrame(data)
df.to_excel("firma_bilgileri.xlsx", index=False)

driver.quit()
print("Veri çekme işlemi tamamlandı!")
