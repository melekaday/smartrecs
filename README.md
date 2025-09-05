# 🎬 SmartRecs – Akıllı Film Önerici Sistemi

SmartRecs, içerik tabanlı bir film öneri sistemidir. Kullanıcılar bir film seçer ve sistem, seçilen filme benzer filmleri önerir. Ayrıca favori filmlerini ekleyebilir ve favori türlerinin analizini görebilir.

---

## 📌 Özellikler

- Film seçimi ve öneri gösterme
- Posterlerle görsel destek
- Favori filmler ekleme ve kaydetme
- Favori filmlerden özel öneriler
- Popüler türler ve favori türlerinin interaktif grafikleri (Plotly)

---

## 🛠️ Kurulum ve Çalıştırma

Repoyu klonla:

```bash
git clone https://github.com/melekaday/smartrecs.git
cd smartrecs

Sanal ortam oluştur ve aktif et:

python -m venv .venv
.\.venv\Scripts\activate  # Windows için
# source .venv/bin/activate  # Mac/Linux için


Gerekli paketleri yükle:

pip install -r requirements.txt
pip install python-dotenv


.env dosyası oluştur ve içine TMDb API key’ini ekle:

API_KEY=YOUR_API_KEY_HERE


Uygulamayı çalıştır:

streamlit run app_streamlit.py
