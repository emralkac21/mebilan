#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MEB İlan Merkezi — Gerçek Veri Sürümü
Milli Eğitim Bakanlığı ve İl MEM sitelerinden canlı veri çeker.
Gereksinimler: pip install requests beautifulsoup4 lxml
"""
import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import threading
import time
import re
import unicodedata
import webbrowser
from datetime import datetime, timedelta
from urllib.parse import urljoin
try:
    import requests
    from bs4 import BeautifulSoup
    REQUESTS_OK = True
except ImportError:
    REQUESTS_OK = False

# ══════════════════════════════════════════════════════════════════════════════
# RENK PALETİ
# ══════════════════════════════════════════════════════════════════════════════
BG       = '#0D1B2A'
BG_CARD  = '#1B2E42'
BG_HOVER = '#243648'
BG_DARK  = '#081422'
HDR      = '#0A1628'
TXT      = '#F0F4F8'
TXT2     = '#94A3B8'
TXT3     = '#64748B'
ACC      = '#C1121F'
GOLD     = '#D4A017'
SUCC     = '#10B981'
WARN     = '#F59E0B'
BORD     = '#1E3A5A'
KREN = {'MEB_MERKEZ':'#C1121F','IL_MEM':'#2563EB','ILCE_MEM':'#7C3AED','OKUL':'#059669'}
KADI = {'MEB_MERKEZ':'MEB Merkez','IL_MEM':'İl MEM','ILCE_MEM':'İlçe MEM','OKUL':'Okul'}
KKISA = {'atama':'Atama','gorevlendirme':'Görevlendirme','duyuru':'Duyuru',
         'proje':'Proje','kurs':'Kurs','diger':'Diğer'}
KAT_RENK = {'Atama':GOLD,'Görevlendirme':SUCC,'Duyuru':ACC,
            'Proje':'#2563EB','Kurs':'#7C3AED','Diğer':TXT3}
ILLER = {
    'Adana':(37.00,35.32),'Adıyaman':(37.76,38.28),'Afyonkarahisar':(38.76,30.54),
    'Ağrı':(39.72,43.05),'Amasya':(40.65,35.84),'Ankara':(39.93,32.85),
    'Antalya':(36.89,30.71),'Artvin':(41.18,41.82),'Aydın':(37.86,27.84),
    'Balıkesir':(39.64,27.88),'Bilecik':(40.15,29.98),'Bingöl':(38.88,40.50),
    'Bitlis':(38.40,42.12),'Bolu':(40.74,31.61),'Burdur':(37.72,30.29),
    'Bursa':(40.18,29.06),'Çanakkale':(40.14,26.41),'Çankırı':(40.60,33.62),
    'Çorum':(40.55,34.96),'Denizli':(37.77,29.09),'Diyarbakır':(37.91,40.22),
    'Edirne':(41.68,26.56),'Elazığ':(38.67,39.22),'Erzincan':(39.75,39.49),
    'Erzurum':(39.90,41.27),'Eskişehir':(39.77,30.52),'Gaziantep':(37.06,37.38),
    'Giresun':(40.91,38.39),'Gümüşhane':(40.46,39.48),'Hakkari':(37.57,43.74),
    'Hatay':(36.40,36.34),'Isparta':(37.76,30.55),'Mersin':(36.79,34.62),
    'İstanbul':(41.01,28.96),'İzmir':(38.42,27.14),'Kars':(40.61,43.09),
    'Kastamonu':(41.38,33.78),'Kayseri':(38.73,35.49),'Kırklareli':(41.73,27.22),
    'Kırşehir':(39.14,34.17),'Kocaeli':(40.76,29.92),'Konya':(37.87,32.48),
    'Kütahya':(39.42,29.98),'Malatya':(38.35,38.32),'Manisa':(38.62,27.43),
    'Kahramanmaraş':(37.59,36.93),'Mardin':(37.31,40.74),'Muğla':(37.22,28.36),
    'Muş':(38.73,41.51),'Nevşehir':(38.62,34.72),'Niğde':(37.97,34.69),
    'Ordu':(40.98,37.88),'Rize':(41.02,40.52),'Sakarya':(40.78,30.40),
    'Samsun':(41.29,36.33),'Siirt':(37.93,41.95),'Sinop':(42.02,35.15),
    'Sivas':(39.75,37.02),'Tekirdağ':(40.98,27.51),'Tokat':(40.32,36.55),
    'Trabzon':(41.00,39.73),'Tunceli':(39.11,39.55),'Şanlıurfa':(37.17,38.80),
    'Uşak':(38.68,29.41),'Van':(38.49,43.38),'Yozgat':(39.82,34.81),
    'Zonguldak':(41.46,31.79),'Aksaray':(38.37,34.03),'Bayburt':(40.26,40.22),
    'Karaman':(37.18,33.22),'Kırıkkale':(39.85,33.51),'Batman':(37.89,41.13),
    'Şırnak':(37.52,42.46),'Bartın':(41.64,32.34),'Ardahan':(41.11,42.70),
    'Iğdır':(39.92,44.05),'Yalova':(40.65,29.27),'Karabük':(41.20,32.63),
    'Kilis':(36.71,37.12),'Osmaniye':(37.07,36.25),'Düzce':(40.84,31.16),
}

# ══════════════════════════════════════════════════════════════════════════════
# YARDIMCI FONKSİYONLAR
# ══════════════════════════════════════════════════════════════════════════════
def slugify_tr(s):
    tr_map = str.maketrans('İıĞğŞşÇçÖöÜü', 'IiGgSsCcOoUu')
    s = s.translate(tr_map).lower()
    s = unicodedata.normalize('NFD', s)
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    s = re.sub(r'[^a-z0-9]', '', s)
    return s

def tahmin_kategori(baslik, ozet=''):
    metin = (baslik + ' ' + (ozet or '')).lower()
    if any(k in metin for k in ['atama','kadro','norm kadro','açıktan','branş öğretmen','müdür ata']):
        return 'atama'
    if any(k in metin for k in ['görevlendirme','geçici görev','ücretli öğretmen','vekil']):
        return 'gorevlendirme'
    if any(k in metin for k in ['kurs','seminer','eğitim programı','sertifika','hizmetiçi','hizmet içi']):
        return 'kurs'
    if any(k in metin for k in ['proje','tübitak','erasmus','avrupa birliği','yarışma']):
        return 'proje'
    return 'duyuru'

def temiz_tarih(tarih_str):
    if not tarih_str:
        return datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    tarih_str = tarih_str.strip()
    ay_tr = {'Ocak':'01','Şubat':'02','Mart':'03','Nisan':'04','Mayıs':'05','Haziran':'06',
             'Temmuz':'07','Ağustos':'08','Eylül':'09','Ekim':'10','Kasım':'11','Aralık':'12'}
    for ay, num in ay_tr.items():
        tarih_str = tarih_str.replace(ay, num)
    for fmt in ['%d.%m.%Y %H:%M:%S','%d.%m.%Y %H:%M','%d.%m.%Y',
                '%Y-%m-%d %H:%M:%S','%Y-%m-%d','%d/%m/%Y','%d-%m-%Y']:
        try:
            return datetime.strptime(tarih_str, fmt).strftime('%Y-%m-%d %H:%M:%S')
        except:
            pass
    return datetime.now().strftime('%Y-%m-%d %H:%M:%S')

HTTP_HEADERS = {
    'User-Agent': ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                   '(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36'),
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'tr-TR,tr;q=0.9,en;q=0.8',
}

def fetch_url(url, timeout=12):
    try:
        r = requests.get(url, headers=HTTP_HEADERS, timeout=timeout, verify=True)
        r.raise_for_status()
        r.encoding = r.apparent_encoding or 'utf-8'
        return BeautifulSoup(r.text, 'lxml')
    except Exception:
        return None

# ══════════════════════════════════════════════════════════════════════════════
# SCRAPERLAR
# ══════════════════════════════════════════════════════════════════════════════
class MEBScraper:
    BASE = 'https://www.meb.gov.tr'
    # ── MEB Merkez ──────────────────────────────────────────────────────────
    def meb_merkez(self, cb=None):
        ilanlar = []
        sayfalar = [
            'https://www.meb.gov.tr/haberler/haberler_duyurular.php',
            'https://www.meb.gov.tr/haberler/haberler_atamalar.php',
            'https://www.meb.gov.tr/haberler/haberler_arsiv.php',
        ]
        for url in sayfalar:
            if cb: cb(f'Çekiliyor: {url}')
            soup = fetch_url(url)
            if not soup:
                continue
            for row in soup.select('table tr'):
                cells = row.find_all(['td','th'])
                if len(cells) < 2:
                    continue
                link = row.find('a', href=True)
                if not link:
                    continue
                baslik = link.get_text(strip=True)
                href = link.get('href','')
                if len(baslik) < 6 or not href:
                    continue
                if not href.startswith('http'):
                    href = urljoin(self.BASE, href)
                tarih_str = ''
                for cell in cells:
                    txt = cell.get_text(strip=True)
                    if re.match(r'\d{2}[.\-/]\d{2}[.\-/]\d{4}', txt):
                        tarih_str = txt; break
                ilanlar.append(dict(
                    baslik=baslik[:200], ozet='',
                    kaynak_url=href, kaynak_turu='MEB_MERKEZ',
                    kaynak_adi='Millî Eğitim Bakanlığı',
                    il_adi=None, ilce_adi=None,
                    ilan_tarihi=temiz_tarih(tarih_str),
                    son_basvuru_tarihi=None,
                    kategori=tahmin_kategori(baslik),
                ))
            for li in soup.select('ul li, .haberler-liste li, .news-list li'):
                link = li.find('a', href=True)
                if not link: continue
                baslik = link.get_text(strip=True)
                href = link.get('href','')
                if len(baslik) < 6 or not href: continue
                if not href.startswith('http'):
                    href = urljoin(self.BASE, href)
                tarih_el = li.find(class_=re.compile(r'tarih|date'))
                tarih_str = tarih_el.get_text(strip=True) if tarih_el else ''
                ilanlar.append(dict(
                    baslik=baslik[:200], ozet='',
                    kaynak_url=href, kaynak_turu='MEB_MERKEZ',
                    kaynak_adi='Millî Eğitim Bakanlığı',
                    il_adi=None, ilce_adi=None,
                    ilan_tarihi=temiz_tarih(tarih_str),
                    son_basvuru_tarihi=None,
                    kategori=tahmin_kategori(baslik),
                ))
        return self._dedupe(ilanlar)

    # ── İl MEM ──────────────────────────────────────────────────────────────
    def il_mem(self, il_adi, cb=None):
        slug = slugify_tr(il_adi)
        base = f'https://{slug}.meb.gov.tr'
        ilanlar = []
        url_desenleri = [
            f'{base}/www/haberler/icerik/list',
            f'{base}/www/duyurular/icerik/list',
            f'{base}/haberler/',
            f'{base}/duyurular/',
            f'{base}/',
        ]
        soup = None
        kullanilan_url = None
        for url in url_desenleri:
            if cb: cb(f'{il_adi}: {url}')
            soup = fetch_url(url, timeout=10)
            if soup and len(soup.get_text(strip=True)) > 150:
                kullanilan_url = url
                break
        if not soup:
            return []
        seciciler = [
            'table.haberler tr, table.liste tr, table tr',
            '.haberler-liste li, .news-list li, .haber-liste li, ul.liste li',
            'article.haber, div.haber-item, .icerik-liste li',
        ]
        for secici in seciciler:
            try:
                elemanlar = soup.select(secici)
            except:
                continue
            if not elemanlar:
                continue
            for el in elemanlar[:30]:
                link = el.find('a', href=True)
                if not link: continue
                baslik = link.get_text(strip=True)
                href = link.get('href','')
                if len(baslik) < 5 or not href: continue
                if not href.startswith('http'):
                    href = urljoin(kullanilan_url, href)
                tarih_el = el.find(class_=re.compile(r'tarih|date|time'))
                if not tarih_el:
                    for td in el.find_all('td'):
                        txt = td.get_text(strip=True)
                        if re.match(r'\d{2}[.\-/]\d{2}[.\-/]\d{4}', txt):
                            tarih_el = td; break
                tarih_str = tarih_el.get_text(strip=True) if tarih_el else ''
                ilanlar.append(dict(
                    baslik=baslik[:200], ozet='',
                    kaynak_url=href, kaynak_turu='IL_MEM',
                    kaynak_adi=f'{il_adi} İl Millî Eğitim Müdürlüğü',
                    il_adi=il_adi, ilce_adi=None,
                    ilan_tarihi=temiz_tarih(tarih_str),
                    son_basvuru_tarihi=None,
                    kategori=tahmin_kategori(baslik),
                ))
            if ilanlar:
                break
        if not ilanlar:
            for a in soup.find_all('a', href=True)[:50]:
                baslik = a.get_text(strip=True)
                href = a.get('href','')
                if len(baslik) < 8 or not href: continue
                if not href.startswith('http'):
                    href = urljoin(kullanilan_url, href)
                if slug not in href and 'meb.gov.tr' not in href: continue
                if href == kullanilan_url: continue
                ilanlar.append(dict(
                    baslik=baslik[:200], ozet='',
                    kaynak_url=href, kaynak_turu='IL_MEM',
                    kaynak_adi=f'{il_adi} İl Millî Eğitim Müdürlüğü',
                    il_adi=il_adi, ilce_adi=None,
                    ilan_tarihi=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    son_basvuru_tarihi=None,
                    kategori=tahmin_kategori(baslik),
                ))
        return self._dedupe(ilanlar)

    # ── İlan Detayı ─────────────────────────────────────────────────────────
    def ilan_detay(self, url):
        soup = fetch_url(url, timeout=10)
        if not soup:
            return ''
        for secici in [
            '.haber-detay','.icerik','.content','.habericerik',
            'article','div#icerik','div#content','div.metin',
        ]:
            try:
                el = soup.select_one(secici)
            except:
                el = None
            if el:
                metin = re.sub(r'\s+', ' ', el.get_text(' ', strip=True))
                if len(metin) > 30:
                    return metin[:700]
        ozet_parca = []
        for p in soup.find_all('p')[:6]:
            t = p.get_text(strip=True)
            if len(t) > 20:
                ozet_parca.append(t)
        return ' '.join(ozet_parca)[:700]

    @staticmethod
    def _dedupe(ilanlar):
        goruldu = set()
        temiz = []
        for i in ilanlar:
            key = i.get('kaynak_url','') or i['baslik'][:60].lower()
            if key not in goruldu:
                goruldu.add(key)
                temiz.append(i)
        return temiz

# ══════════════════════════════════════════════════════════════════════════════
# VERİTABANI
# ══════════════════════════════════════════════════════════════════════════════
class MEBDatabase:
    def __init__(self, path='meb_ilan.db'):
        self.conn = sqlite3.connect(path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self._lock = threading.Lock()
        self._setup()

    def _setup(self):
        with self._lock:
            c = self.conn.cursor()
            c.executescript("""
            CREATE TABLE IF NOT EXISTS ilanlar (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                baslik TEXT NOT NULL,
                ozet TEXT,
                kaynak_url TEXT UNIQUE,
                kaynak_turu TEXT,
                kaynak_adi TEXT,
                il_adi TEXT,
                ilce_adi TEXT,
                ilan_tarihi TEXT,
                son_basvuru_tarihi TEXT,
                kategori TEXT,
                aktif INTEGER DEFAULT 1,
                kaydedildi INTEGER DEFAULT 0
            );
            CREATE INDEX IF NOT EXISTS idx_tarih ON ilanlar(ilan_tarihi DESC);
            CREATE INDEX IF NOT EXISTS idx_kaynak ON ilanlar(kaynak_turu);
            CREATE INDEX IF NOT EXISTS idx_il ON ilanlar(il_adi);
            CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT);
            CREATE TABLE IF NOT EXISTS scrape_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                kaynak TEXT, durum TEXT, ilan_sayisi INTEGER DEFAULT 0,
                zaman TEXT DEFAULT (datetime('now','localtime'))
            );
            """)
            mevcut = {r[1] for r in c.execute("PRAGMA table_info(ilanlar)")}
            if 'eklendi' not in mevcut:
                c.execute("ALTER TABLE ilanlar ADD COLUMN eklendi TEXT")
                c.execute("UPDATE ilanlar SET eklendi = datetime('now','localtime')")
            self.conn.commit()

    def ekle(self, ilanlar):
        yeni = 0
        with self._lock:
            c = self.conn.cursor()
            for ilan in ilanlar:
                try:
                    c.execute("""
                    INSERT OR IGNORE INTO ilanlar
                    (baslik,ozet,kaynak_url,kaynak_turu,kaynak_adi,
                     il_adi,ilce_adi,ilan_tarihi,son_basvuru_tarihi,kategori)
                    VALUES (?,?,?,?,?,?,?,?,?,?)
                    """, (ilan['baslik'], ilan.get('ozet',''),
                          ilan.get('kaynak_url'), ilan['kaynak_turu'], ilan['kaynak_adi'],
                          ilan.get('il_adi'), ilan.get('ilce_adi'),
                          ilan.get('ilan_tarihi'), ilan.get('son_basvuru_tarihi'),
                          ilan.get('kategori','duyuru')))
                    if c.rowcount > 0:
                        yeni += 1
                except Exception:
                    pass
            self.conn.commit()
        return yeni

    def ozet_guncelle(self, url, ozet):
        with self._lock:
            c = self.conn.cursor()
            c.execute("UPDATE ilanlar SET ozet=? WHERE kaynak_url=?", (ozet, url))
            self.conn.commit()

    def scrape_log(self, kaynak, durum, sayi=0):
        with self._lock:
            c = self.conn.cursor()
            c.execute("INSERT INTO scrape_log (kaynak,durum,ilan_sayisi) VALUES (?,?,?)",
                      (kaynak, durum, sayi))
            c.execute("INSERT OR REPLACE INTO meta VALUES ('guncelleme', ?)",
                      (datetime.now().strftime('%H:%M'),))
            self.conn.commit()

    def get_ilanlar(self, kaynaklar=None, kategori=None, il=None,
                    arama=None, kaydedilen=False, gun=None):
        q = "SELECT * FROM ilanlar WHERE aktif=1"
        p = []
        if kaynaklar:
            ph = ','.join('?'*len(kaynaklar))
            q += f" AND kaynak_turu IN ({ph})"
            p.extend(kaynaklar)
        if kategori and kategori != 'Tümü':
            kat_key = {v:k for k,v in KKISA.items()}.get(kategori, kategori)
            q += " AND kategori=?"; p.append(kat_key)
        if il and il != 'Tüm İller':
            q += " AND il_adi=?"; p.append(il)
        if arama:
            q += " AND (baslik LIKE ? OR ozet LIKE ? OR kaynak_adi LIKE ?)"
            s = f'%{arama}%'; p += [s,s,s]
        if kaydedilen:
            q += " AND kaydedildi=1"
        if gun:
            lim = (datetime.now()-timedelta(days=gun)).strftime('%Y-%m-%d')
            q += " AND ilan_tarihi >= ?"; p.append(lim)
        q += " ORDER BY ilan_tarihi DESC, id DESC LIMIT 300"
        with self._lock:
            c = self.conn.cursor()
            c.execute(q, p)
            return [dict(r) for r in c.fetchall()]

    def toggle_kaydet(self, ilan_id):
        with self._lock:
            c = self.conn.cursor()
            c.execute("UPDATE ilanlar SET kaydedildi=1-kaydedildi WHERE id=?", (ilan_id,))
            self.conn.commit()
            c.execute("SELECT kaydedildi FROM ilanlar WHERE id=?", (ilan_id,))
            return c.fetchone()[0]

    def stats(self):
        with self._lock:
            c = self.conn.cursor()
            today = datetime.now().strftime('%Y-%m-%d')
            c.execute("SELECT COUNT(*) FROM ilanlar WHERE eklendi LIKE ? AND aktif=1", (f'{today}%',))
            bugun = c.fetchone()[0]
            c.execute("SELECT COUNT(*) FROM ilanlar WHERE kaynak_turu='MEB_MERKEZ' AND aktif=1")
            meb = c.fetchone()[0]
            c.execute("SELECT COUNT(DISTINCT il_adi) FROM ilanlar WHERE il_adi IS NOT NULL AND aktif=1")
            aktif_il = c.fetchone()[0]
            c.execute("SELECT value FROM meta WHERE key='guncelleme'")
            r = c.fetchone()
            return dict(bugun=bugun, meb=meb, aktif_il=aktif_il,
                        gun_saat=r[0] if r else '--:--')

    def toplam(self):
        with self._lock:
            c = self.conn.cursor()
            c.execute("SELECT COUNT(*) FROM ilanlar WHERE aktif=1")
            return c.fetchone()[0]

    def il_sayilari(self):
        with self._lock:
            c = self.conn.cursor()
            c.execute("SELECT il_adi, COUNT(*) FROM ilanlar WHERE il_adi IS NOT NULL AND aktif=1 GROUP BY il_adi")
            return {r[0]: r[1] for r in c.fetchall()}

    def close(self):
        self.conn.close()

# ══════════════════════════════════════════════════════════════════════════════
# SCRAPE YÖNETİCİSİ
# ══════════════════════════════════════════════════════════════════════════════
class ScrapeManager:
    ONCELIKLI_ILLER = [
        'Ankara','İstanbul','İzmir','Bursa','Antalya','Samsun',
        'Konya','Gaziantep','Mersin','Kayseri','Eskişehir','Trabzon',
        'Diyarbakır','Hatay','Manisa','Balıkesir','Kocaeli','Adana',
    ]
    def __init__(self, db, on_progress=None, on_done=None):
        self.db = db
        self.on_progress = on_progress
        self.on_done     = on_done
        self.scraper     = MEBScraper()
        self._stop       = threading.Event()
        self._thread     = None

    def baslat(self):
        if self._thread and self._thread.is_alive():
            return
        self._stop.clear()
        self._thread = threading.Thread(target=self._calistir, daemon=True)
        self._thread.start()

    def durdur(self):
        self._stop.set()

    def _cb(self, mesaj, yuzde=None):
        if self.on_progress:
            self.on_progress(mesaj, yuzde)

    def _calistir(self):
        toplam_yeni = 0
        self._cb('MEB Merkez duyurular çekiliyor...', 3)
        try:
            ilanlar = self.scraper.meb_merkez(cb=lambda m: self._cb(m))
            yeni = self.db.ekle(ilanlar)
            toplam_yeni += yeni
            self.db.scrape_log('MEB_MERKEZ', 'OK', yeni)
            self._cb(f'MEB Merkez: {len(ilanlar)} ilan bulundu, {yeni} yeni eklendi ✓', 12)
        except Exception as e:
            self.db.scrape_log('MEB_MERKEZ', f'HATA: {e}', 0)
            self._cb(f'MEB Merkez hata: {e}', 12)
        if self._stop.is_set():
            if self.on_done: self.on_done(toplam_yeni)
            return

        tum_iller = self.ONCELIKLI_ILLER + [
            il for il in ILLER.keys() if il not in self.ONCELIKLI_ILLER
        ]
        n = len(tum_iller)
        for idx, il in enumerate(tum_iller):
            if self._stop.is_set():
                break
            yuzde = 12 + int((idx / n) * 85)
            self._cb(f'İl MEM taranıyor: {il}  ({idx+1}/{n})', yuzde)
            try:
                ilanlar = self.scraper.il_mem(il)
                yeni = self.db.ekle(ilanlar)
                toplam_yeni += yeni
                self.db.scrape_log(f'IL_{il}', 'OK', yeni)
                if yeni > 0:
                    self._cb(f'{il}: {yeni} yeni ilan ✓', yuzde)
            except Exception as e:
                self.db.scrape_log(f'IL_{il}', f'HATA: {e}', 0)
            time.sleep(0.25)
        self._cb('Tüm kaynaklar tamamlandı!', 100)
        if self.on_done:
            self.on_done(toplam_yeni)

# ══════════════════════════════════════════════════════════════════════════════
# KAYDIRILAN ÇERÇEVE
# ══════════════════════════════════════════════════════════════════════════════
class ScrollFrame(tk.Frame):
    def __init__(self, parent, bg=BG, **kw):
        super().__init__(parent, bg=bg, **kw)
        self.canvas = tk.Canvas(self, bg=bg, highlightthickness=0, bd=0)
        self.vsb    = ttk.Scrollbar(self, orient='vertical', command=self.canvas.yview)
        self.inner  = tk.Frame(self.canvas, bg=bg)
        self._win   = self.canvas.create_window((0,0), window=self.inner, anchor='nw')
        self.canvas.configure(yscrollcommand=self.vsb.set)
        self.vsb.pack(side='right', fill='y')
        self.canvas.pack(side='left', fill='both', expand=True)
        self.inner.bind('<Configure>', lambda e: self.canvas.configure(
            scrollregion=self.canvas.bbox('all')))
        self.canvas.bind('<Configure>', lambda e: self.canvas.itemconfig(self._win, width=e.width))
        self.canvas.bind('<Enter>', lambda e: (
            self.canvas.bind_all('<MouseWheel>', self._mw),
            self.canvas.bind_all('<Button-4>', self._mw),
            self.canvas.bind_all('<Button-5>', self._mw),
        ))
        self.canvas.bind('<Leave>', lambda e: (
            self.canvas.unbind_all('<MouseWheel>'),
            self.canvas.unbind_all('<Button-4>'),
            self.canvas.unbind_all('<Button-5>'),
        ))
    def _mw(self, e):
        if e.num == 4: self.canvas.yview_scroll(-1,'units')
        elif e.num == 5: self.canvas.yview_scroll(1,'units')
        else: self.canvas.yview_scroll(int(-1*(e.delta/120)),'units')
    def clear(self):
        for w in self.inner.winfo_children(): w.destroy()
        self.canvas.yview_moveto(0)

# ══════════════════════════════════════════════════════════════════════════════
# İLAN DETAY PENCERESİ
# ══════════════════════════════════════════════════════════════════════════════
class IlanDetay(tk.Toplevel):
    def __init__(self, parent, ilan, db, on_kaydet=None):
        super().__init__(parent)
        self.ilan      = ilan
        self.db        = db
        self.on_kaydet = on_kaydet
        self.title(ilan['baslik'][:70])
        self.geometry('740x640')
        self.configure(bg=BG)
        self.resizable(True, True)
        self.lift(); self.focus_force()
        renk = KREN.get(ilan['kaynak_turu'], ACC)
        kat  = KKISA.get(ilan.get('kategori',''), ilan.get('kategori',''))
        tk.Frame(self, bg=renk, height=6).pack(fill='x')
        sf = ScrollFrame(self, bg=BG); sf.pack(fill='both', expand=True)
        body = sf.inner
        pad  = tk.Frame(body, bg=BG, padx=28, pady=20); pad.pack(fill='both', expand=True)
        br = tk.Frame(pad, bg=BG); br.pack(anchor='w', pady=(0,10))
        tk.Label(br, text=f'  {KADI.get(ilan["kaynak_turu"],"")}  ',
                 bg=renk, fg='white', font=('Arial',9,'bold'), padx=6, pady=3).pack(side='left')
        tk.Label(br, text=f'  {kat}  ',
                 bg=KAT_RENK.get(kat, TXT3), fg='white',
                 font=('Arial',9,'bold'), padx=6, pady=3).pack(side='left', padx=(6,0))
        tk.Label(pad, text=ilan['baslik'], bg=BG, fg=TXT,
                 font=('Arial',15,'bold'), wraplength=680, justify='left').pack(anchor='w', pady=(0,6))
        tr = tk.Frame(pad, bg=BG); tr.pack(anchor='w', pady=(0,12))
        if ilan.get('ilan_tarihi'):
            tk.Label(tr, text=f"📅  Yayın: {ilan['ilan_tarihi'][:10]}",
                     bg=BG, fg=TXT2, font=('Arial',10)).pack(side='left')
        if ilan.get('son_basvuru_tarihi'):
            tk.Label(tr, text=f"    ⏰  Son başvuru: {ilan['son_basvuru_tarihi'][:10]}",
                     bg=BG, fg=WARN, font=('Arial',10)).pack(side='left')
        tk.Frame(pad, bg=BORD, height=1).pack(fill='x', pady=8)
        url = ilan.get('kaynak_url','')
        ur  = tk.Frame(pad, bg=BG); ur.pack(anchor='w', pady=(0,8))
        tk.Label(ur, text='🌐  Kaynak:', bg=BG, fg=TXT2, font=('Arial',10)).pack(side='left')
        lnk = tk.Label(ur, text=(url[:80]+'...' if len(url)>80 else url),
                       bg=BG, fg='#60A5FA', font=('Arial',10,'underline'), cursor='hand2')
        lnk.pack(side='left', padx=(4,0))
        lnk.bind('<Button-1>', lambda e: webbrowser.open(url))
        tk.Frame(pad, bg=BORD, height=1).pack(fill='x', pady=8)
        self._ozet_frame = tk.Frame(pad, bg=BG_CARD, padx=16, pady=14)
        self._ozet_frame.pack(fill='x')
        tk.Label(self._ozet_frame, text='İlan İçeriği', bg=BG_CARD, fg=TXT2,
                 font=('Arial',10,'bold')).pack(anchor='w', pady=(0,6))
        self._ozet_txt = tk.Text(self._ozet_frame, bg=BG_CARD, fg=TXT, font=('Arial',11),
                                 wrap='word', height=8, relief='flat', bd=0,
                                 highlightthickness=0)
        self._ozet_txt.pack(fill='x')
        ozet = ilan.get('ozet','')
        if ozet and len(ozet) > 10:
            self._ozet_txt.insert('1.0', ozet)
        else:
            self._ozet_txt.insert('1.0', 'İçerik yükleniyor...')
        threading.Thread(target=self._ozet_yukle, args=(url,), daemon=True).start()
        self._ozet_txt.config(state='disabled')
        tk.Frame(pad, bg=BORD, height=1).pack(fill='x', pady=12)
        br2 = tk.Frame(pad, bg=BG); br2.pack(anchor='w')
        self._kyd_text = tk.StringVar(value='🔖 Kaydedildi' if ilan.get('kaydedildi') else '🔖 Kaydet')
        self.kyd_btn = tk.Button(br2, textvariable=self._kyd_text,
                                 bg=GOLD if ilan.get('kaydedildi') else BG_CARD,
                                 fg='white', font=('Arial',10,'bold'),
                                 relief='flat', cursor='hand2', padx=14, pady=7,
                                 command=self._toggle_kaydet)
        self.kyd_btn.pack(side='left', padx=(0,8))
        tk.Button(br2, text='🌐  Kaynağa Git', bg=ACC, fg='white',
                  font=('Arial',10,'bold'), relief='flat', cursor='hand2',
                  padx=14, pady=7, command=lambda: webbrowser.open(url)).pack(side='left', padx=(0,8))
        tk.Button(br2, text='✕  Kapat', bg=BG_CARD, fg=TXT2,
                  font=('Arial',10), relief='flat', cursor='hand2',
                  padx=14, pady=7, command=self.destroy).pack(side='left')

    def _ozet_yukle(self, url):
        scraper = MEBScraper()
        ozet = scraper.ilan_detay(url)
        if not ozet:
            ozet = 'Sayfa içeriği çekilemedi. Kaynağa giderek tam ilanı görüntüleyebilirsiniz.'
        try:
            self._ozet_txt.config(state='normal')
            self._ozet_txt.delete('1.0','end')
            self._ozet_txt.insert('1.0', ozet)
            self._ozet_txt.config(state='disabled')
            if len(ozet) > 20:
                self.db.ozet_guncelle(url, ozet)
        except:
            pass

    def _toggle_kaydet(self):
        yeni = self.db.toggle_kaydet(self.ilan['id'])
        self.ilan['kaydedildi'] = yeni
        self._kyd_text.set('🔖 Kaydedildi' if yeni else '🔖 Kaydet')
        self.kyd_btn.config(bg=GOLD if yeni else BG_CARD)
        if self.on_kaydet: self.on_kaydet()

# ══════════════════════════════════════════════════════════════════════════════
# GÜNCELLEME PENCERESİ
# ══════════════════════════════════════════════════════════════════════════════
class GuncellemePenceresi(tk.Toplevel):
    def __init__(self, parent, scrape_mgr, on_tamamlandi=None):
        super().__init__(parent)
        self.scrape_mgr    = scrape_mgr
        self.on_tamamlandi = on_tamamlandi
        self.title('Veri Güncelleniyor')
        self.geometry('560x400')
        self.configure(bg=BG)
        self.resizable(False, False)
        self.lift(); self.focus_force()
        tk.Frame(self, bg=ACC, height=5).pack(fill='x')
        pad = tk.Frame(self, bg=BG, padx=24, pady=18); pad.pack(fill='both', expand=True)
        tk.Label(pad, text='🔄  MEB Veri Güncelleme', bg=BG, fg=TXT,
                 font=('Arial',15,'bold')).pack(anchor='w')
        tk.Label(pad, text='MEB ve 81 il sitesi taranıyor, yeni ilanlar ekleniyor.',
                 bg=BG, fg=TXT2, font=('Arial',10)).pack(anchor='w', pady=(4,14))
        s = ttk.Style()
        s.configure('Meb.Horizontal.TProgressbar', troughcolor=BG_CARD,
                    background=ACC, bordercolor=BG, lightcolor=ACC, darkcolor=ACC)
        self._pb = ttk.Progressbar(pad, orient='horizontal', mode='determinate',
                                   style='Meb.Horizontal.TProgressbar', length=500)
        self._pb.pack(fill='x', pady=(0,10))
        self._durum = tk.Label(pad, text='Başlatılıyor...', bg=BG, fg=TXT2,
                               font=('Arial',9), wraplength=500, justify='left')
        self._durum.pack(anchor='w')
        lf = tk.Frame(pad, bg=BG_CARD, padx=1, pady=1)
        lf.pack(fill='both', expand=True, pady=10)
        self._log = tk.Text(lf, bg=BG_CARD, fg=TXT2, font=('Courier',8),
                            relief='flat', bd=0, state='disabled', height=9,
                            highlightthickness=0)
        log_sb = ttk.Scrollbar(lf, orient='vertical', command=self._log.yview)
        self._log.configure(yscrollcommand=log_sb.set)
        log_sb.pack(side='right', fill='y')
        self._log.pack(fill='both', expand=True, padx=6, pady=6)
        br = tk.Frame(pad, bg=BG); br.pack(fill='x')
        tk.Label(br, text='İptal ederseniz o ana kadar çekilen veriler korunur.',
                 bg=BG, fg=TXT3, font=('Arial',8)).pack(side='left')
        self._iptal_btn = tk.Button(br, text='Durdur', bg=BG_CARD, fg=TXT2,
                                    font=('Arial',10), relief='flat', cursor='hand2',
                                    padx=12, pady=5, command=self._iptal)
        self._iptal_btn.pack(side='right')
        scrape_mgr.on_progress = self._progress
        scrape_mgr.on_done     = self._done

    def _log_yaz(self, mesaj):
        try:
            self._log.config(state='normal')
            self._log.insert('end', f'[{datetime.now().strftime("%H:%M:%S")}] {mesaj}\n')
            self._log.see('end')
            self._log.config(state='disabled')
        except:
            pass

    def _progress(self, mesaj, yuzde=None):
        try:
            self.after(0, lambda: self._durum.config(text=mesaj))
            self.after(0, lambda: self._log_yaz(mesaj))
            if yuzde is not None:
                self.after(0, lambda: self._pb.config(value=yuzde))
        except:
            pass

    def _done(self, toplam_yeni):
        try:
            self.after(0, lambda: self._pb.config(value=100))
            self.after(0, lambda: self._durum.config(
                text=f'✅  Tamamlandı! {toplam_yeni} yeni ilan eklendi.', fg=SUCC))
            self.after(0, lambda: self._iptal_btn.config(
                text='Kapat', bg=SUCC, fg='white', command=self.destroy))
            if self.on_tamamlandi:
                self.after(500, self.on_tamamlandi)
        except:
            pass

    def _iptal(self):
        self.scrape_mgr.durdur()
        self.destroy()

# ══════════════════════════════════════════════════════════════════════════════
# KAYITLI İLANLAR ARŞİV PENCERESİ (YENİ)
# ══════════════════════════════════════════════════════════════════════════════
class KaydedilenlerPenceresi(tk.Toplevel):
    def __init__(self, parent, db):
        super().__init__(parent)
        self.db = db
        self.parent_app = parent
        self.title("💾 Kaydedilen İlanlar")
        self.geometry("920x650")
        self.configure(bg=BG)
        self.resizable(True, True)
        self.lift(); self.focus_force()
        self._arama_var = tk.StringVar()
        self._build_ui()
        self._refresh()

    def _build_ui(self):
        hdr = tk.Frame(self, bg=HDR, height=60); hdr.pack(fill='x'); hdr.pack_propagate(False)
        tk.Label(hdr, text="💾  Kaydedilen İlan Arşivi", bg=HDR, fg=TXT,
                 font=('Arial',14,'bold')).pack(side='left', padx=16, pady=12)

        sf = tk.Frame(hdr, bg='#12263D', padx=2, pady=2)
        sf.pack(side='right', fill='y', expand=True, padx=12, pady=10)
        tk.Label(sf, text='🔍', bg='#12263D', fg=TXT2, font=('Arial',12)).pack(side='left', padx=(6,2))
        self._srch = tk.Entry(sf, textvariable=self._arama_var, bg='#12263D', fg=TXT3,
                              insertbackground=TXT, font=('Arial',11), relief='flat', bd=0)
        self._srch.pack(side='left', fill='both', expand=True, pady=6)
        self._srch.insert(0, "Kaydedilenlerde ara...")
        self._srch.bind('<FocusIn>', lambda e: (self._srch.delete(0,'end'), self._srch.config(fg=TXT)) if self._srch.get()=="Kaydedilenlerde ara..." else None)
        self._srch.bind('<FocusOut>', lambda e: (self._srch.insert(0,"Kaydedilenlerde ara..."), self._srch.config(fg=TXT3)) if not self._srch.get() else None)
        self._arama_var.trace('w', lambda *_: self.after(300, self._refresh))

        self._list_sf = ScrollFrame(self, bg=BG)
        self._list_sf.pack(fill='both', expand=True, padx=8, pady=8)

    def _refresh(self):
        arama = self._arama_var.get()
        if arama == "Kaydedilenlerde ara...": arama = ""
        ilanlar = self.db.get_ilanlar(kaydedilen=True, arama=arama if arama else None)
        self._list_sf.clear()
        if not ilanlar:
            e = tk.Frame(self._list_sf.inner, bg=BG); e.pack(fill='x', pady=40)
            tk.Label(e, text="📂", bg=BG, fg=TXT3, font=('Arial',32)).pack()
            tk.Label(e, text="Kaydedilmiş ilan bulunamadı.", bg=BG, fg=TXT3, font=('Arial',12)).pack(pady=6)
            return
        for ilan in ilanlar:
            self._make_card(self._list_sf.inner, ilan)

    def _make_card(self, parent, ilan):
        renk = KREN.get(ilan['kaynak_turu'], ACC)
        kat  = KKISA.get(ilan.get('kategori',''), ilan.get('kategori',''))
        outer = tk.Frame(parent, bg=BG, pady=2); outer.pack(fill='x', padx=8)
        card  = tk.Frame(outer, bg=BG_CARD); card.pack(fill='x')
        tk.Frame(card, bg=renk, width=4).pack(side='left', fill='y')
        body  = tk.Frame(card, bg=BG_CARD, padx=12, pady=8)
        body.pack(side='left', fill='both', expand=True)

        top = tk.Frame(body, bg=BG_CARD); top.pack(fill='x', pady=(0,2))
        tk.Label(top, text=f"  {KADI.get(ilan['kaynak_turu'],'')}  ", bg=renk, fg='white',
                 font=('Arial',8,'bold'), padx=4, pady=2).pack(side='left')
        if ilan.get('il_adi'):
            tk.Label(top, text=f" — {ilan['il_adi']}", bg=BG_CARD, fg=TXT2, font=('Arial',9)).pack(side='left', padx=4)
        tk.Label(top, text=f"📅 {ilan.get('ilan_tarihi','')[:10]}", bg=BG_CARD, fg=TXT2, font=('Arial',9)).pack(side='right')
        tk.Label(top, text=f"  {kat}  ", bg=KAT_RENK.get(kat, TXT3), fg='white',
                 font=('Arial',8,'bold'), padx=3, pady=1).pack(side='right', padx=2)

        tk.Label(body, text=ilan['baslik'], bg=BG_CARD, fg=TXT,
                 font=('Arial',11,'bold'), wraplength=550, justify='left', anchor='w').pack(fill='x', pady=(2,4))

        ozet = ilan.get('ozet','')
        if ozet and len(ozet) > 5:
            tk.Label(body, text=(ozet[:100]+'...' if len(ozet)>100 else ozet),
                     bg=BG_CARD, fg=TXT2, font=('Arial',9), wraplength=550, justify='left').pack(fill='x', pady=(0,4))

        bot = tk.Frame(body, bg=BG_CARD); bot.pack(fill='x')
        url = ilan.get('kaynak_url','')
        tk.Label(bot, text=f"🌐 {url[:45]}", bg=BG_CARD, fg=TXT3, font=('Arial',8)).pack(side='left')
        tk.Button(bot, text='Detay →', bg=ACC, fg='white', font=('Arial',8,'bold'),
                  relief='flat', cursor='hand2', padx=6, pady=2,
                  command=lambda i=ilan: IlanDetay(self, i, self.db, self._refresh)).pack(side='right', padx=(0,6))
        tk.Button(bot, text='🗑 Kayıttan Çıkar', bg=BG_HOVER, fg=TXT2, font=('Arial',8),
                  relief='flat', cursor='hand2', padx=6, pady=2,
                  command=lambda i=ilan: self._kayit_kaldir(i)).pack(side='right', padx=(0,4))

    def _kayit_kaldir(self, ilan):
        self.db.toggle_kaydet(ilan['id'])
        if hasattr(self.parent_app, '_refresh'): self.parent_app._refresh()
        self._refresh()

# ══════════════════════════════════════════════════════════════════════════════
# ANA UYGULAMA
# ══════════════════════════════════════════════════════════════════════════════
class MEBApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('MEB İlan Merkezi')
        self.geometry('1340x840')
        self.minsize(1000,660)
        self.configure(bg=BG)
        self.db         = MEBDatabase()
        self.scrape_mgr = ScrapeManager(self.db)
        self._tip_win   = None
        self._city_map  = {}
        self.secili_il  = None
        self.kv        = {k: tk.BooleanVar(value=True) for k in KREN}
        self.kat_var   = tk.StringVar(value='Tümü')
        self.il_var    = tk.StringVar(value='Tüm İller')
        self.tarih_var = tk.StringVar(value='Tümü')
        self.arama_var = tk.StringVar()
        self._style()
        self._build()
        self.after(600,  self._draw_map)
        self.after(800,  self._refresh)
        if self.db.toplam() == 0 and REQUESTS_OK:
            self.after(1500, self._ilk_cekis)
        self.protocol('WM_DELETE_WINDOW', self._kapat)

    def _style(self):
        s = ttk.Style(self); s.theme_use('clam')
        s.configure('TScrollbar', background=BG_CARD, troughcolor=BG,
                    arrowcolor=TXT2, bordercolor=BG, gripcount=0)
        s.configure('TCombobox', fieldbackground=BG_CARD, background=BG_CARD,
                    foreground=TXT, arrowcolor=TXT2, selectbackground=BG_HOVER)
        s.map('TCombobox', fieldbackground=[('readonly',BG_CARD)],
              foreground=[('readonly',TXT)])

    def _ilk_cekis(self):
        c = messagebox.askyesno(
            'İlk Veri Çekişi',
            'Veritabanı boş.\n'
            'MEB ve 81 il MEM sitesinden gerçek ilanlar çekilsin mi?\n'
            '(Arka planda çalışır, birkaç dakika sürer)',
            parent=self)
        if c:
            self._guncelle_baslat()

    # ─── Build ───────────────────────────────────────────────────────────────
    def _build(self):
        self._build_header()
        self._build_stats()
        self._build_main()
        self._build_status()

    def _build_header(self):
        hdr = tk.Frame(self, bg=HDR, height=64); hdr.pack(fill='x')
        hdr.pack_propagate(False)
        row = tk.Frame(hdr, bg=HDR); row.pack(fill='both', expand=True, padx=18)
        lo = tk.Frame(row, bg=HDR); lo.pack(side='left', fill='y')
        tk.Label(lo, text='●', bg=HDR, fg=ACC, font=('Arial',22,'bold')).pack(side='left', pady=15)
        tk.Label(lo, text=' MEB İlan Merkezi', bg=HDR, fg=TXT, font=('Arial',16,'bold')).pack(side='left')
        sf = tk.Frame(row, bg='#12263D', padx=2, pady=2)
        sf.pack(side='left', fill='y', expand=True, padx=20, pady=11)
        tk.Label(sf, text='🔍', bg='#12263D', fg=TXT2, font=('Arial',13)).pack(side='left', padx=(8,2))
        self._srch = tk.Entry(sf, textvariable=self.arama_var,
                              bg='#12263D', fg=TXT3, insertbackground=TXT,
                              font=('Arial',12), relief='flat', bd=0)
        self._srch.pack(side='left', fill='both', expand=True, pady=7)
        self._srch.insert(0,'İlan, kurum veya il ara...')
        self._srch.bind('<FocusIn>',  lambda e: (self._srch.delete(0,'end'), self._srch.config(fg=TXT)) if self._srch.get()=='İlan, kurum veya il ara...' else None)
        self._srch.bind('<FocusOut>', lambda e: (self._srch.insert(0,'İlan, kurum veya il ara...'), self._srch.config(fg=TXT3)) if not self._srch.get() else None)
        self._srch.bind('<Return>', lambda e: self._refresh())
        self.arama_var.trace('w', lambda *_: self.after(400, self._refresh))
        tk.Button(sf, text='Ara', bg=ACC, fg='white', font=('Arial',10,'bold'),
                  relief='flat', cursor='hand2', padx=14,
                  command=self._refresh).pack(side='right', padx=6, pady=5)
        rb = tk.Frame(row, bg=HDR); rb.pack(side='right', fill='y')
        self._kyd_btn = tk.Button(rb, text='💾 Kayıtlı İlanlar',
                                  bg=BG_CARD, fg=TXT2, font=('Arial',10),
                                  relief='flat', cursor='hand2', padx=10, pady=6,
                                  command=self._toggle_kyd)
        self._kyd_btn.pack(side='right', pady=14, padx=(0,4))
        self._guncelle_btn = tk.Button(rb, text='🔄 Güncelle',
                                       bg=ACC, fg='white', font=('Arial',10,'bold'),
                                       relief='flat', cursor='hand2', padx=10, pady=6,
                                       command=self._guncelle_baslat,
                                       state='normal' if REQUESTS_OK else 'disabled')
        self._guncelle_btn.pack(side='right', pady=14, padx=4)

    def _build_stats(self):
        bar = tk.Frame(self, bg=BG_DARK, height=90); bar.pack(fill='x')
        bar.pack_propagate(False)
        row = tk.Frame(bar, bg=BG_DARK); row.pack(side='left', padx=18, pady=10)
        st   = self.db.stats()
        data = [
            ('📋', str(st['bugun']),        'Bugün Eklenen',  ACC),
            ('🏛️', str(st['meb']),          'MEB Merkez',     '#2563EB'),
            ('🗺️', f"{st['aktif_il']}/81",  'Aktif İl',       '#7C3AED'),
            ('⏰', st['gun_saat'],           'Son Güncelleme', SUCC),
        ]
        self._stat_labels = []
        for ico, val, lbl, clr in data:
            c = tk.Frame(row, bg=BG_CARD, padx=18, pady=8); c.pack(side='left', padx=(0,10))
            top = tk.Frame(c, bg=BG_CARD); top.pack(fill='x')
            tk.Label(top, text=ico, bg=BG_CARD, fg=clr, font=('Arial',18)).pack(side='left')
            v = tk.Label(top, text=val, bg=BG_CARD, fg=TXT, font=('Arial',20,'bold'))
            v.pack(side='left', padx=(8,0))
            self._stat_labels.append(v)
            tk.Label(c, text=lbl, bg=BG_CARD, fg=TXT2, font=('Arial',9)).pack(anchor='w')
            tk.Frame(c, bg=clr, height=3).pack(fill='x', pady=(4,0))
        if not REQUESTS_OK:
            tk.Label(row, text='⚠  pip install requests beautifulsoup4 lxml',
                     bg=BG_DARK, fg=WARN, font=('Arial',9)).pack(side='left', padx=16)

    def _update_stats(self):
        st   = self.db.stats()
        vals = [str(st['bugun']), str(st['meb']), f"{st['aktif_il']}/81", st['gun_saat']]
        for lbl, val in zip(self._stat_labels, vals):
            try: lbl.config(text=val)
            except: pass

    def _build_main(self):
        main  = tk.Frame(self, bg=BG); main.pack(fill='both', expand=True)
        left  = tk.Frame(main, bg=BG, width=560)
        left.pack(side='left', fill='both', expand=True)
        left.pack_propagate(False)
        right = tk.Frame(main, bg=BG_DARK, width=460)
        right.pack(side='right', fill='both')
        right.pack_propagate(False)
        self._build_filters(left)
        self._build_list_area(left)
        self._build_map(right)

    def _build_filters(self, parent):
        fp = tk.Frame(parent, bg=BG_CARD); fp.pack(fill='x', padx=8, pady=(8,4))
        body = tk.Frame(fp, bg=BG_CARD, padx=14, pady=10); body.pack(fill='x')
        tk.Label(body, text='FİLTRELER', bg=BG_CARD, fg=TXT3,
                 font=('Arial',9,'bold')).pack(anchor='w', pady=(0,8))
        cols = tk.Frame(body, bg=BG_CARD); cols.pack(fill='x')
        c1 = tk.Frame(cols, bg=BG_CARD); c1.pack(side='left', anchor='n', padx=(0,18))
        tk.Label(c1, text='Kaynak', bg=BG_CARD, fg=TXT2, font=('Arial',9,'bold')).pack(anchor='w', pady=(0,4))
        for kt, var in self.kv.items():
            row = tk.Frame(c1, bg=BG_CARD); row.pack(anchor='w', pady=1)
            tk.Checkbutton(row, variable=var, bg=BG_CARD, fg=TXT,
                           activebackground=BG_CARD, selectcolor=BG_CARD,
                           font=('Arial',9), cursor='hand2',
                           command=self._refresh).pack(side='left')
            tk.Label(row, text='●', bg=BG_CARD, fg=KREN[kt], font=('Arial',11)).pack(side='left')
            tk.Label(row, text=KADI[kt], bg=BG_CARD, fg=TXT, font=('Arial',9)).pack(side='left')
        c2 = tk.Frame(cols, bg=BG_CARD); c2.pack(side='left', anchor='n', padx=(0,18))
        tk.Label(c2, text='Kategori', bg=BG_CARD, fg=TXT2, font=('Arial',9,'bold')).pack(anchor='w', pady=(0,4))
        for k in ['Tümü'] + list(KKISA.keys()):
            lbl = k if k=='Tümü' else KKISA[k]
            tk.Radiobutton(c2, text=lbl, variable=self.kat_var, value=k,
                           bg=BG_CARD, fg=TXT, activebackground=BG_CARD,
                           selectcolor=BG_CARD, font=('Arial',9), cursor='hand2',
                           command=self._refresh).pack(anchor='w', pady=1)
        c3 = tk.Frame(cols, bg=BG_CARD); c3.pack(side='left', anchor='n')
        tk.Label(c3, text='İl Seç', bg=BG_CARD, fg=TXT2, font=('Arial',9,'bold')).pack(anchor='w', pady=(0,4))
        il_cb = ttk.Combobox(c3, textvariable=self.il_var,
                             values=['Tüm İller']+sorted(ILLER.keys()),
                             state='readonly', width=17, font=('Arial',9))
        il_cb.pack(anchor='w')
        il_cb.bind('<<ComboboxSelected>>', lambda e: (
            setattr(self,'secili_il', self.il_var.get() if self.il_var.get()!='Tüm İller' else None),
            self._refresh(), self._draw_map()
        ))
        tk.Label(c3, text='', bg=BG_CARD).pack(pady=3)
        tk.Label(c3, text='Tarih', bg=BG_CARD, fg=TXT2, font=('Arial',9,'bold')).pack(anchor='w', pady=(0,4))
        tarih_cb = ttk.Combobox(c3, textvariable=self.tarih_var,
                                values=['Tümü','Bugün','Bu Hafta','Bu Ay'],
                                state='readonly', width=17, font=('Arial',9))
        tarih_cb.pack(anchor='w')
        tarih_cb.bind('<<ComboboxSelected>>', lambda e: self._refresh())
        tk.Button(c3, text='↺ Sıfırla', bg=BG, fg=TXT2, font=('Arial',9),
                  relief='flat', cursor='hand2', pady=3,
                  command=self._reset_filters).pack(anchor='w', pady=(8,0))

    def _build_list_area(self, parent):
        hdr = tk.Frame(parent, bg=BG, padx=10, pady=4); hdr.pack(fill='x')
        self._count_lbl = tk.Label(hdr, text='Yükleniyor...', bg=BG, fg=TXT2, font=('Arial',10))
        self._count_lbl.pack(side='left')
        tk.Label(hdr, text='↓ En Yeni', bg=BG, fg=TXT3, font=('Arial',9)).pack(side='right')
        self._list_sf = ScrollFrame(parent, bg=BG)
        self._list_sf.pack(fill='both', expand=True, padx=8, pady=(0,8))

    def _build_map(self, parent):
        hdr = tk.Frame(parent, bg=BG_DARK, padx=12, pady=8); hdr.pack(fill='x')
        tk.Label(hdr, text='🗺️  TÜRKİYE HARİTASI', bg=BG_DARK, fg=TXT2,
                 font=('Arial',9,'bold')).pack(side='left')
        self._map_filter_btn = tk.Button(hdr, text='✕ Filtreyi Kaldır',
                                         bg=ACC, fg='white', font=('Arial',8),
                                         relief='flat', cursor='hand2',
                                         command=self._reset_map_filter)
        leg = tk.Frame(parent, bg=BG_DARK, padx=12, pady=4); leg.pack(fill='x')
        for kt, clr in KREN.items():
            f = tk.Frame(leg, bg=BG_DARK); f.pack(side='left', padx=(0,10))
            tk.Label(f, text='●', bg=BG_DARK, fg=clr, font=('Arial',10)).pack(side='left')
            tk.Label(f, text=KADI[kt], bg=BG_DARK, fg=TXT3, font=('Arial',8)).pack(side='left')
        self._map = tk.Canvas(parent, bg='#091826',
                              highlightthickness=1, highlightbackground=BORD)
        self._map.pack(fill='both', expand=True, padx=8, pady=8)
        self._map.bind('<Configure>', lambda e: self.after(50, self._draw_map))
        self._map.bind('<Motion>',    self._map_motion)
        self._map.bind('<Leave>',     self._tip_hide)
        self._map.bind('<Button-1>',  self._map_click)
        tk.Label(parent, text='Şehre tıklayarak filtreleyin',
                 bg=BG_DARK, fg=TXT3, font=('Arial',8)).pack(pady=(0,6))

    def _build_status(self):
        sb = tk.Frame(self, bg='#060F1A', height=26); sb.pack(fill='x', side='bottom')
        sb.pack_propagate(False)
        dot_clr = SUCC if REQUESTS_OK else WARN
        dot_txt = 'Çevrimiçi' if REQUESTS_OK else 'requests kurulu değil'
        tk.Label(sb, text='●', bg='#060F1A', fg=dot_clr, font=('Arial',9)).pack(side='left', padx=(10,2))
        tk.Label(sb, text=dot_txt, bg='#060F1A', fg=dot_clr, font=('Arial',9)).pack(side='left')
        self._status = tk.Label(sb, bg='#060F1A', fg=TXT3,
                                text='MEB İlan Merkezi — meb.gov.tr ve bağlı kaynaklar',
                                font=('Arial',9))
        self._status.pack(side='left', padx=12)
        tk.Label(sb, text='meb.gov.tr', bg='#060F1A', fg=TXT3, font=('Arial',9)).pack(side='right', padx=10)

    # ─── Harita ──────────────────────────────────────────────────────────────
    def _ll_to_xy(self, lat, lng, w, h):
        lat0,lat1,lng0,lng1,px,py = 35.7,42.3,25.4,45.1,22,16
        cw,ch = w-2*px, h-2*py
        return px+(lng-lng0)/(lng1-lng0)*cw, py+(lat1-lat)/(lat1-lat0)*ch

    def _draw_map(self):
        c = self._map; c.delete('all')
        w,h = c.winfo_width(), c.winfo_height()
        if w<20 or h<20: return
        c.create_rectangle(0,0,w,h, fill='#091826', outline='')
        for x in range(0,w,45): c.create_line(x,0,x,h, fill='#0D2540', width=1)
        for y in range(0,h,45): c.create_line(0,y,w,y, fill='#0D2540', width=1)
        sayilar = self.db.il_sayilari()
        self._city_map = {}
        BUYUK = {'İstanbul','Ankara','İzmir','Bursa','Antalya','Samsun','Konya','Gaziantep','Trabzon','Diyarbakır'}
        for il, (lat,lng) in ILLER.items():
            x,y   = self._ll_to_xy(lat, lng, w, h)
            sayi  = sayilar.get(il, 0)
            r     = max(4, min(5+sayi*1.2, 12))
            sec   = (il == self.secili_il)
            if sec:
                renk = GOLD; r += 4
                c.create_oval(x-r-3,y-r-3,x+r+3,y+r+3, fill='', outline=GOLD, width=2)
            elif sayi > 0:
                renk = '#2563EB'
                c.create_oval(x-r-2,y-r-2,x+r+2,y+r+2, fill='', outline='#1E40AF', width=1)
            else:
                renk = '#1A3A55'
            item = c.create_oval(x-r,y-r,x+r,y+r, fill=renk, outline='', tags=('city',))
            self._city_map[item] = il
            if il in BUYUK:
                c.create_text(x, y-r-4, text=il, fill=TXT2 if sayi>0 else TXT3,
                              font=('Arial',7), anchor='s')

    def _city_at(self, x, y):
        items = self._map.find_overlapping(x-7,y-7,x+7,y+7)
        for it in reversed(items):
            if it in self._city_map: return self._city_map[it]
        return None

    def _map_motion(self, e):
        il = self._city_at(e.x, e.y)
        if il:
            self._map.config(cursor='hand2')
            self._tip_show(e.x_root, e.y_root, il)
        else:
            self._map.config(cursor='')
            self._tip_hide()

    def _map_click(self, e):
        il = self._city_at(e.x, e.y)
        if not il: return
        if self.secili_il == il:
            self.secili_il = None; self.il_var.set('Tüm İller')
            self._map_filter_btn.pack_forget()
        else:
            self.secili_il = il; self.il_var.set(il)
            self._map_filter_btn.pack(side='right')
        self._refresh(); self._draw_map()

    def _reset_map_filter(self):
        self.secili_il = None; self.il_var.set('Tüm İller')
        self._map_filter_btn.pack_forget()
        self._refresh(); self._draw_map()

    def _tip_show(self, rx, ry, il):
        self._tip_hide()
        sayi = self.db.il_sayilari().get(il, 0)
        tw = tk.Toplevel(self); tw.wm_overrideredirect(True)
        tw.wm_geometry(f'+{rx+14}+{ry+10}')
        f = tk.Frame(tw, bg='#1E3A5A', padx=10, pady=7, relief='solid', bd=1); f.pack()
        tk.Label(f, text=il, bg='#1E3A5A', fg=TXT, font=('Arial',10,'bold')).pack(anchor='w')
        tk.Label(f, text=f'{sayi} ilan', bg='#1E3A5A', fg=TXT2, font=('Arial',9)).pack(anchor='w')
        if sayi: tk.Label(f, text='▶ Tıkla → Filtrele', bg='#1E3A5A', fg=GOLD,
                          font=('Arial',8)).pack(anchor='w', pady=(2,0))
        self._tip_win = tw

    def _tip_hide(self, e=None):
        if self._tip_win:
            try: self._tip_win.destroy()
            except: pass
        self._tip_win = None

    # ─── Liste ───────────────────────────────────────────────────────────────
    def _refresh(self, *_):
        kaynaklar = [k for k,v in self.kv.items() if v.get()]
        kat  = self.kat_var.get()
        il   = self.il_var.get()
        srch = self.arama_var.get()
        if srch == 'İlan, kurum veya il ara...': srch = ''
        gun  = {'Bugün':1,'Bu Hafta':7,'Bu Ay':30}.get(self.tarih_var.get())
        ilanlar = self.db.get_ilanlar(
            kaynaklar=kaynaklar or None, kategori=kat, il=il,
            arama=srch, kaydedilen=False, gun=gun)
        self._count_lbl.config(text=f'{len(ilanlar)} ilan')
        self._list_sf.clear()
        if not ilanlar:
            e = tk.Frame(self._list_sf.inner, bg=BG); e.pack(fill='x', padx=8, pady=50)
            tk.Label(e, text='📭', bg=BG, fg=TXT3, font=('Arial',36)).pack()
            if self.db.toplam() == 0 and REQUESTS_OK:
                tk.Label(e, text='Henüz veri yok.\n"Güncelle" butonuna tıklayarak\nMEB sitelerinden ilanları çekin.',
                         bg=BG, fg=TXT3, font=('Arial',11), justify='center').pack(pady=6)
                tk.Button(e, text='🔄 Şimdi Güncelle', bg=ACC, fg='white',
                          font=('Arial',11,'bold'), relief='flat', cursor='hand2',
                          padx=16, pady=8, command=self._guncelle_baslat).pack(pady=8)
            else:
                tk.Label(e, text='Filtreye uygun ilan bulunamadı.',
                         bg=BG, fg=TXT3, font=('Arial',12)).pack(pady=6)
                tk.Button(e, text='Filtreleri Sıfırla', bg=ACC, fg='white',
                          font=('Arial',10,'bold'), relief='flat', cursor='hand2',
                          padx=12, pady=5, command=self._reset_filters).pack(pady=4)
            return
        for ilan in ilanlar:
            self._make_card(self._list_sf.inner, ilan)

    def _make_card(self, parent, ilan):
        renk = KREN.get(ilan['kaynak_turu'], ACC)
        kat  = KKISA.get(ilan.get('kategori',''), ilan.get('kategori',''))
        outer = tk.Frame(parent, bg=BG, pady=2); outer.pack(fill='x', padx=8)
        card  = tk.Frame(outer, bg=BG_CARD, cursor='hand2'); card.pack(fill='x')
        tk.Frame(card, bg=renk, width=5).pack(side='left', fill='y')
        body  = tk.Frame(card, bg=BG_CARD, padx=12, pady=10)
        body.pack(side='left', fill='both', expand=True)
        top = tk.Frame(body, bg=BG_CARD); top.pack(fill='x', pady=(0,4))
        tk.Label(top, text=f'  {KADI.get(ilan["kaynak_turu"],"")}  ',
                 bg=renk, fg='white', font=('Arial',8,'bold'), padx=4, pady=2).pack(side='left')
        if ilan.get('il_adi'):
            tk.Label(top, text=f' — {ilan["il_adi"]}',
                     bg=BG_CARD, fg=TXT2, font=('Arial',9)).pack(side='left')
        tarih_str = ilan.get('ilan_tarihi','')[:10]
        try: tarih_str = datetime.strptime(tarih_str,'%Y-%m-%d').strftime('%d %b %Y')
        except: pass
        tk.Label(top, text=f'📅 {tarih_str}',
                 bg=BG_CARD, fg=TXT2, font=('Arial',9)).pack(side='right')
        tk.Label(top, text=f'  {kat}  ',
                 bg=KAT_RENK.get(kat, TXT3), fg='white',
                 font=('Arial',8,'bold'), padx=4, pady=2).pack(side='right', padx=(0,6))
        bl = tk.Label(body, text=ilan['baslik'], bg=BG_CARD, fg=TXT,
                      font=('Arial',11,'bold'), wraplength=400,
                      justify='left', anchor='w', cursor='hand2')
        bl.pack(fill='x', pady=(2,4))
        ozet = ilan.get('ozet','')
        if ozet and len(ozet) > 5:
            oz = ozet[:110]+'...' if len(ozet)>110 else ozet
            tk.Label(body, text=oz, bg=BG_CARD, fg=TXT2, font=('Arial',9),
                     wraplength=400, justify='left', anchor='w').pack(fill='x', pady=(0,6))
        bot = tk.Frame(body, bg=BG_CARD); bot.pack(fill='x')
        url = ilan.get('kaynak_url','')
        url_s = url[:40]+'...' if len(url)>40 else url
        tk.Label(bot, text=f'🌐 {url_s}', bg=BG_CARD, fg=TXT3, font=('Arial',8)).pack(side='left')
        is_kyd = bool(ilan.get('kaydedildi'))
        kv = tk.StringVar(value='🔖 Kaydedildi' if is_kyd else '🔖 Kaydet')
        kb = tk.Button(bot, textvariable=kv,
                       bg=GOLD if is_kyd else BG_HOVER, fg='white',
                       font=('Arial',8), relief='flat', cursor='hand2', padx=6, pady=2)
        kb.pack(side='right', padx=(4,0))
        def _kyd(i=ilan, btn=kb, var=kv):
            y = self.db.toggle_kaydet(i['id']); i['kaydedildi'] = y
            var.set('🔖 Kaydedildi' if y else '🔖 Kaydet')
            btn.config(bg=GOLD if y else BG_HOVER)
        kb.config(command=_kyd)
        tk.Button(bot, text='Detay →', bg=ACC, fg='white',
                  font=('Arial',8,'bold'), relief='flat', cursor='hand2',
                  padx=7, pady=2,
                  command=lambda i=ilan: IlanDetay(self, i, self.db, self._refresh)
        ).pack(side='right')
        def _enter(e, ws=[card,body,top,bot,bl]):
            for w in ws:
                try: w.config(bg=BG_HOVER)
                except: pass
            for row in [top, bot]:
                for w in row.winfo_children():
                    try:
                        if w.cget('bg') == BG_CARD: w.config(bg=BG_HOVER)
                    except: pass
        def _leave(e, ws=[card,body,top,bot,bl]):
            for w in ws:
                try: w.config(bg=BG_CARD)
                except: pass
            for row in [top, bot]:
                for w in row.winfo_children():
                    try:
                        if w.cget('bg') == BG_HOVER: w.config(bg=BG_CARD)
                    except: pass
        for w in [card, body, bl, outer]:
            w.bind('<Enter>', _enter)
            w.bind('<Leave>', _leave)
            w.bind('<Button-1>', lambda e, i=ilan: IlanDetay(self, i, self.db, self._refresh))

    # ─── Güncelleme ──────────────────────────────────────────────────────────
    def _guncelle_baslat(self):
        if not REQUESTS_OK:
            messagebox.showerror('Kütüphane Eksik',
                                 'Gerçek veri için şu komutu çalıştırın:\n'
                                 'pip install requests beautifulsoup4 lxml', parent=self)
            return
        self._guncelle_btn.config(state='disabled', text='⏳ Güncelleniyor...')
        GuncellemePenceresi(self, self.scrape_mgr, on_tamamlandi=self._guncelleme_bitti)
        self.scrape_mgr.baslat()

    def _guncelleme_bitti(self):
        self._guncelle_btn.config(state='normal', text='🔄 Güncelle')
        self._update_stats()
        self._refresh()
        self._draw_map()
        self._status.config(
            text=f'Son güncelleme: {datetime.now().strftime("%H:%M:%S")} — Toplam {self.db.toplam()} ilan')

    # ─── Yardımcı ─────────────────────────────────────────────────────────────
    def _reset_filters(self):
        for v in self.kv.values(): v.set(True)
        self.kat_var.set('Tümü'); self.il_var.set('Tüm İller')
        self.tarih_var.set('Tümü'); self.arama_var.set('')
        self._srch.delete(0,'end')
        self._srch.insert(0,'İlan, kurum veya il ara...')
        self._srch.config(fg=TXT3)
        self.secili_il = None
        try: self._map_filter_btn.pack_forget()
        except: pass
        self._kyd_btn.config(bg=BG_CARD, fg=TXT2)
        self._refresh(); self._draw_map()

    def _toggle_kyd(self):
        KaydedilenlerPenceresi(self, self.db)

    def _kapat(self):
        self.scrape_mgr.durdur()
        self.db.close()
        self.destroy()

# ══════════════════════════════════════════════════════════════════════════════
if __name__ == '__main__':
    if not REQUESTS_OK:
        root = tk.Tk(); root.withdraw()
        messagebox.showwarning('Kütüphane Eksik',
                               'Gerçek veri çekimi için:\n'
                               'pip install requests beautifulsoup4 lxml\n'
                               'Uygulama boş veritabanıyla başlayacak.', parent=root)
        root.destroy()
    app = MEBApp()
    app.mainloop()