# 🏛️ MEB İlan Merkezi
MEB İlan Merkezi, Milli Eğitim Bakanlığı merkez teşkilatı ve 81 il müdürlüğünün web sitelerini anlık olarak tarayan, duyuru, atama ve görevlendirme ilanlarını tek bir panelde toplayan masaüstü bir otomasyon aracıdır.

## ✨ Özellikler
* **Canlı Veri Kazıma (Scraping):** 81 ilin MEM sitelerini ve merkez teşkilat sayfalarını asenkron olarak tarar.
* **İnteraktif Türkiye Haritası:** Şehirlere göre ilan yoğunluğunu görebilir ve harita üzerinden filtreleme yapabilirsiniz.
* **Akıllı Kategori Tahmini:** İlan başlıklarını analiz ederek *Atama, Görevlendirme, Kurs, Proje* gibi kategorilere otomatik ayırır.
* **Yerel Veritabanı:** Çekilen tüm veriler SQLite ile bilgisayarınızda saklanır, çevrimdışı erişim imkanı sunar.
* **Gelişmiş Filtreleme:** Kurum türü, ilan tarihi ve anahtar kelimeye göre hızlı arama.
* **Arşiv Sistemi:** Önemli ilanları kaydederek daha sonra hızlıca erişebilirsiniz.

## 🚀 Kurulum

1.  **Depoyu klonlayın:**
    ```bash
    git clone [https://github.com/kullaniciadi/mebilan.git](https://github.com/kullaniciadi/mebilan.git)
    cd meb-ilan-merkezi
    ```

2.  **Gerekli kütüphaneleri yükleyin:**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Uygulamayı çalıştırın:**
    ```bash
    python MEB.py
    ```

## 🛠️ Teknik Detaylar

* **Dil:** Python 3.x
* **Arayüz:** Tkinter (Custom Dark Theme)
* **Veritabanı:** SQLite3
* **Parser:** BeautifulSoup4 (lxml engine)
* **Threading:** Veri çekme işlemleri arayüzü dondurmamak için arka planda (Worker Thread) yürütülür.

## ⚖️ Yasal Uyarı
Bu uygulama eğitim amaçlı geliştirilmiştir. Veriler halka açık MEB web sitelerinden çekilmektedir. Verilerin güncelliği ve doğruluğu ilgili kurumların web sitelerine bağlıdır.
