from botlar import bot_dongusu_baslat
import math
import os
import random
import subprocess

from kivy.animation import Animation
from kivy.app import App
from kivy.clock import Clock
from kivy.core.audio import SoundLoader
from kivy.core.window import Window
from kivy.graphics import Color, Ellipse, Line, Rectangle, Triangle
from kivy.uix.button import Button
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.widget import Widget

Window.clearcolor = (0.14, 0.11, 0.09, 1)

VERTIGO_SES_DOSYASI = "Verity-2026-12-19-13-33-YAA-ALLLAAHH-BİSMİLLLAHHH.mp3"

MAX_ARABA_KM = 100_000_000_000
GENISLETILMIS_MAX_KM = 100_000_000_000
BENZIN_BITME_SURESI = 10 * 3600  # 10 saat (36.000 saniye)
CEPHANE_ADET = 10_000
SAVAS_ENVANTER_ADET = 100_000

EZAN_SATIRLARI = [
    "Allahu ekber, Allahu ekber...",
    "Allahu ekber, Allahu ekber...",
    "Eşhedü en la ilahe illallah...",
    "Eşhedü enne Muhammeden resulullah...",
    "Hayye ale's-salah... Hayye ale'l-felah...",
    "Allahu ekber, Allahu ekber. La ilahe illallah.",
]

MUTFAK_ALTYAZILARI = [
    "Anne: 'Soğanları ince doğrayalım, Doritos sakın kediyi korkutma!'",
    "Doritos: 'Dayan dayan abla, %100 şans gelse bile kedi hala uyanık!'",
]

ARABA_DIYALOGLARI = [
    'Doritos: "Kanki ne yapıyorsun? Araban da fena imiş ha."',
    (
        'Biz: "Kanki tabii ki olacak lan. Yoksa ananı senin araba zaten Doritos'
        ' oğlum."'
    ),
    (
        'Doritos: "Evet, zaten Doritos\'um ben. Hadi şuradan bir değirmenci'
        ' dayı aç."'
    ),
]

DEYIRMENCI_SARKISI = [
    "🎵 Değirmenci dayı, değirmenci dayı, unun bitmiş mi?",
    "🎵 İki çuval buğdayım var, öğütmeye geldim dayı...",
    "🎵 Su akar, taş döner, değirmenci dayı un eler!",
    "🎵 Çark döner, un iner, Doritos arabada halay çeker!",
]

ODA_SIRASI = [6, 7, 8, 9, 10]
ODA_ADLARI = {
    6: "1/5 YATAK ODASI",
    7: "2/5 MUTFAK",
    8: "3/5 OTURMA ODASI",
    9: "4/5 MİSAFİR ODASI",
    10: "5/5 TÜM ODALARDAN & EVDEN ÇIKIŞ",
}


class DoritosGTA5RPoyunu(Widget):

  def __init__(self, **kwargs):
    super().__init__(**kwargs)

    self.secili_karakter = "DOVMELI"
    self.oyun_basladi = False

    self.bolum = 0
    self.onceki_bolum = 0
    self.ilerleme = 0.0
    self.oda_adim_sayac = 0.0

    # --- VERTİGO (SARI TOP) ---
    self.vertigo_aktif = False
    self.vertigo_x = Window.width * 0.5
    self.vertigo_y = Window.height * 0.55
    self.vertigo_vx = 240.0
    self.vertigo_vy = 180.0
    self.vertigo_r = 44.0
    self.vertigo_sure = 0.0

    # --- SAVAŞ & YÜKLENİYOR DURUMU ---
    self.savas_yukleme = 0.0
    self.savas_bizim_can = 10000
    self.savas_bizim_max = 10000
    self.savas_dusman_can = 7000
    self.savas_dusman_max = 7000
    self.savas_klon_sayisi = 6
    self.savas_dusman_sayisi = 6

    # --- SES DOSYALARI ---
    self.ses_cache = {}
    self._dut_event = None
    self._dut_sayaci = 0

    # --- KEDİ MAMA, KALP, MARKETÇİ CEMAL & YARATICI ---
    self.kedi_mama_adet = 0
    self.kedi_ac = True
    self.kedi_kalp_sure = 0.0
    self.kedi_doydu_yazisi_sure = 0.0
    self.marketci_cemal_konustu = False
    self.oyun_gun = 0
    self.yaratici_geldi = False
    self.etkilesim_altyazi = ""
    self.etkilesim_altyazi_sure = 0.0

    # Para & Banka & Benzin Mekanikleri
    self.para = 2500
    self.para_birikim = 0.0
    self.banka_bakiye = 5000
    self.benzin = 100.0
    self.benzin_bitme_suresi = float(BENZIN_BITME_SURESI)
    self.benzin_uyarisi_aktif = False
    self.didit_sayaci = 0.0
    self.yan_benzinlik_gorunur = False

    # Harita & Dünya Sınırları
    self.dunya_sinir = 3500.0
    self.dunya_x = 0.0
    self.dunya_y = 0.0
    self.aktif_max_km = MAX_ARABA_KM

    # Zafer sonrası Barış Görüşmesi / Reddet Durumu
    self.victory_bekleme_sayac = 0.0
    self.teslim_secimi_aktif = False
    self.baris_tamamlandi = False
    self.reddedildi_dev_dunya = False

    # Oyun İçi Canlı Saat (18:56 başlangıç)
    self.oyun_dakika = 18 * 60 + 56
    self.saat_sayac = 0.0

    # Araba, KM Sınırı & Diyalog Durumu
    self.arabada_mi = False
    self.araba_km = 0
    self.araba_km_birikim = 0.0
    self.boss_tetiklendi_km = True
    self.araba_x = 0.0
    self.araba_hiz = 0.0
    self.teker_aci = 0.0
    self.diyalog_aktif = False
    self.diyalog_index = 0
    self.diyalog_sure = 0.0

    # Boss: SOSİSLER KRALI
    self.boss_aktif = False
    self.boss_can = 60
    self.boss_max_can = 60
    self.boss_sallanti = 0.0
    self.kedi_ekipte = False
    self.roket_efekt_sure = 0.0
    self.sosis_makine_efekt_sure = 0.0

    # Değirmenci Dayı Müziği Durumu
    self.deyirmenci_muzik_aktif = False
    self.turku_index = 0
    self.turku_sayac = 0.0
    self.turku_ses = None
    self._turku_dosyasini_yukle()

    # Sağa / Sola Bakma
    self.bakis_yonu = 0.0
    self.bizim_ev_mesafe = 1.0
    self.komsunun_ev_mesafe = 1.0
    self.komsu_evinde = False

    # Siyah-Beyaz Kedi & Doritos Yeme Şansı Durumu
    self.kedi_x = 0.0
    self.kedi_mesafe = 0.85
    self.kedi_uyanik = True
    self.kedi_yendi_sayac = 0
    self.kedi_ziplama = 0.0
    self.doritos_yeme_sansi = None
    self.doritos_hamle_efekt = 0.0

    # Oyuncu (FPS)
    self.oyuncu_x = 0.0
    self.ziplama_y = 0.0
    self.ziplama_hiz = 0.0
    self.havada_mi = False
    self.ev_x = 0.0
    self.ev_z = 0.0
    self.kol_sallanma = 0.0
    self.kalp_atisi = 0.0
    self.saklaniyor = False
    self.nefes = 100.0
    self.can = 550
    self.max_can = 550
    self.turbo_sure = 0.0
    self.turbo_oda_modu = False
    self.skor = 0.0
    self.oyun_bitti = False
    self.kazandi = False

    # Mutfak alt yazı durumu
    self.mutfak_altyazi_aktif = False
    self.mutfak_altyazi_index = 0
    self.mutfak_altyazi_sure = 0.0

    # Sesli Ezan Durumu
    self.ezan_ses = None
    self.ezan_sure = 0.0
    self.ezan_adim_sure = 0.0
    self.ezan_index = 0
    self._ezan_dosyasini_yukle()

    # Dev Doritos
    self.cips_x = 0.0
    self.cips_mesafe = 1.0
    self.cips_can = 17
    self.doritos_arkadas = True
    self.gta5_sevgili_aktif = False

    # Yeni Düşman NPC
    self.npc_aktif = False
    self.npc_x = 0.35
    self.npc_mesafe = 0.95
    self.npc_can = 2
    self.npc_yakalandi = 0

    # Efektler
    self.patlama_sure = 0.0
    self.su_efekt_sure = 0.0
    self.bilgi_mesaj = ""
    self.bilgi_sure = 0.0

    # Envanter
    self.masa_bomba_var = True
    self.masa_su_var = True
    self.envanter_bomba = 0
    self.envanter_roket = 0
    self.envanter_su = 0
    self.envanter_sosis_makine = 0

    # Portal
    self.hedef_x = 0.2

    # Joystick (Sol Alt)
    self.joy_merkez_x = 110
    self.joy_merkez_y = 140
    self.joy_dis_r = 72
    self.joy_ic_r = 32
    self.joy_x = self.joy_merkez_x
    self.joy_y = self.joy_merkez_y
    self.joy_aktif = False
    self.yon_x = 0.0
    self.yon_y = 0.0

    # --- KARAKTER SEÇİM EKRANI ---
    self.secim_baslik = Label(
        text="KARAKTERİNİ SEÇ VE UYAN!",
        font_size="22sp",
        halign="center",
        valign="middle",
        color=(1, 0.85, 0.2, 1),
        size=(Window.width - 40, 55),
        pos=(20, Window.height * 0.72),
    )
    self.secim_baslik.bind(size=self.secim_baslik.setter("text_size"))
    self.add_widget(self.secim_baslik)

    self.btn_sec_doritos = Button(
        text="DORİTOS OLARAK UYAN",
        font_size="16sp",
        background_color=(0.85, 0.42, 0.05, 1),
        size=(260, 62),
        pos=(Window.width / 2 - 130, Window.height * 0.56),
    )
    self.btn_sec_doritos.bind(on_press=lambda x: self.karakter_sec("DORITOS"))
    self.add_widget(self.btn_sec_doritos)

    self.btn_sec_dovmeli = Button(
        text="EYMEN (DÖVMELİ KOL)",
        font_size="16sp",
        background_color=(0.15, 0.45, 0.75, 1),
        size=(260, 62),
        pos=(Window.width / 2 - 130, Window.height * 0.44),
    )
    self.btn_sec_dovmeli.bind(on_press=lambda x: self.karakter_sec("DOVMELI"))
    self.add_widget(self.btn_sec_dovmeli)

    self.btn_sec_gta5 = Button(
        text="GTA 5 KARAKTERİ OL",
        font_size="16sp",
        background_color=(0.12, 0.58, 0.28, 1),
        size=(260, 62),
        pos=(Window.width / 2 - 130, Window.height * 0.32),
    )
    self.btn_sec_gta5.bind(on_press=lambda x: self.karakter_sec("GTA5"))
    self.add_widget(self.btn_sec_gta5)

    self.btn_basla = Button(
        text="OYUNA BAŞLA",
        font_size="20sp",
        background_color=(0.75, 0.18, 0.4, 1),
        size=(240, 72),
        pos=(Window.width / 2 - 120, Window.height * 0.16),
    )
    self.btn_basla.bind(on_press=self.oyunu_baslat)
    self.add_widget(self.btn_basla)

    # --- OYUN İÇİ WIDGET'LAR ---
    self.hud_label = Label(
        text="🕒 18:56 | 💰 2.500 | 0 KM | Can: 550 | Skor: 0",
        font_size="10.5sp",
        halign="center",
        valign="middle",
        color=(1, 0.9, 0.3, 1),
        size=(Window.width - 24, 24),
        pos=(12, Window.height - 28),
    )
    self.hud_label.bind(size=self.hud_label.setter("text_size"))
    self.add_widget(self.hud_label)

    self.boss_label = Label(
        text="BANKA: 5.000 | BENZİN: %100 | MAMA: 0",
        font_size="10.5sp",
        halign="center",
        valign="middle",
        color=(1, 0.65, 0.18, 1),
        size=(Window.width - 24, 22),
        pos=(12, Window.height - 50),
    )
    self.boss_label.bind(size=self.boss_label.setter("text_size"))
    self.add_widget(self.boss_label)

    self.sans_label = Label(
        text="YEME ŞANSI: --",
        font_size="11.5sp",
        halign="center",
        valign="middle",
        color=(0.4, 1.0, 0.8, 1),
        size=(Window.width - 24, 20),
        pos=(12, Window.height - 70),
    )
    self.sans_label.bind(size=self.sans_label.setter("text_size"))
    self.add_widget(self.sans_label)

    self.bilgi_label = Label(
        text="",
        font_size="11sp",
        halign="center",
        valign="middle",
        color=(0.35, 1, 0.55, 1),
        size=(Window.width - 280, 36),
        pos=(140, Window.height - 112),
    )
    self.bilgi_label.bind(size=self.bilgi_label.setter("text_size"))
    self.add_widget(self.bilgi_label)

    self.altyazi_label = Label(
        text="",
        font_size="13.5sp",
        halign="center",
        valign="middle",
        color=(1.0, 0.95, 0.25, 1),
        size=(Window.width - 280, 62),
        pos=(140, 255),
    )
    self.altyazi_label.bind(size=self.altyazi_label.setter("text_size"))
    self.add_widget(self.altyazi_label)

    # Sol Grup Tuşları
    sol_w = 118
    sol_x = 8
    self.btn_savas = Button(
        text="⚔ SAVAŞA GİT",
        font_size="9.5sp",
        color=(1, 1, 1, 1),
        background_color=(0.90, 0.12, 0.12, 1),
        size=(sol_w, 30),
        pos=(sol_x, Window.height - 131),
    )
    self.btn_savas.bind(on_press=self.savas_yukleme_baslat)
    self.add_widget(self.btn_savas)

    self.btn_araba = Button(
        text="🚗 ARABA BİN",
        font_size="9.5sp",
        color=(1, 1, 1, 1),
        background_color=(0.82, 0.24, 0.14, 1),
        size=(sol_w, 30),
        pos=(sol_x, Window.height - 165),
    )
    self.btn_araba.bind(on_press=self.araba_toggle)
    self.add_widget(self.btn_araba)

    self.btn_deyirmenci = Button(
        text="🎵 DEĞİRMENCİ DAYI",
        font_size="8.8sp",
        color=(1, 1, 1, 1),
        background_color=(0.65, 0.45, 0.12, 1),
        size=(sol_w, 30),
        pos=(sol_x, Window.height - 199),
    )
    self.btn_deyirmenci.bind(on_press=self.deyirmenci_muzik_ac)
    self.add_widget(self.btn_deyirmenci)

    self.btn_boss = Button(
        text="👑 SOSİSLER KRALI",
        font_size="8.8sp",
        color=(1, 1, 1, 1),
        background_color=(0.75, 0.12, 0.12, 1),
        size=(sol_w, 30),
        pos=(sol_x, Window.height - 233),
    )
    self.btn_boss.bind(on_press=self.sosisler_krali_baslat)
    self.add_widget(self.btn_boss)

    self.btn_vertigo = Button(
        text="🟡 VERTİGO",
        font_size="9.5sp",
        color=(0.08, 0.08, 0.08, 1),
        background_color=(1.0, 0.88, 0.05, 1),
        size=(sol_w, 30),
        pos=(sol_x, Window.height - 267),
    )
    self.btn_vertigo.bind(on_press=self.vertigo_tetikle)
    self.add_widget(self.btn_vertigo)

    self.btn_market = Button(
        text="🛒 MARKET",
        font_size="9.5sp",
        color=(1, 1, 1, 1),
        background_color=(0.85, 0.48, 0.10, 1),
        size=(sol_w, 30),
        pos=(sol_x, Window.height - 301),
    )
    self.btn_market.bind(on_press=self.markete_git)
    self.add_widget(self.btn_market)

    self.btn_okul = Button(
        text="🏫 OKUL",
        font_size="9.5sp",
        color=(1, 1, 1, 1),
        background_color=(0.20, 0.44, 0.78, 1),
        size=(sol_w, 30),
        pos=(sol_x, Window.height - 335),
    )
    self.btn_okul.bind(on_press=self.okula_git)
    self.add_widget(self.btn_okul)

    self.btn_banka = Button(
        text="🏦 BANKA",
        font_size="9.5sp",
        color=(1, 1, 1, 1),
        background_color=(0.14, 0.56, 0.34, 1),
        size=(sol_w, 30),
        pos=(sol_x, Window.height - 369),
    )
    self.btn_banka.bind(on_press=self.bankaya_git)
    self.add_widget(self.btn_banka)

    self.btn_benzinlik = Button(
        text="⛽ BENZİNLİK",
        font_size="9.2sp",
        color=(1, 1, 1, 1),
        background_color=(0.68, 0.24, 0.10, 1),
        size=(sol_w, 30),
        pos=(sol_x, Window.height - 403),
    )
    self.btn_benzinlik.bind(on_press=self.benzinlige_git)
    self.add_widget(self.btn_benzinlik)

    self.btn_cami = Button(
        text="🕌 CAMİYE GİT",
        font_size="9.2sp",
        color=(1, 1, 1, 1),
        background_color=(0.12, 0.55, 0.45, 1),
        size=(sol_w, 30),
        pos=(sol_x, Window.height - 437),
    )
    self.btn_cami.bind(on_press=self.camiye_git)
    self.add_widget(self.btn_cami)

    self.btn_telefon = Button(
        text="📱 TELEFON",
        font_size="9.5sp",
        color=(1, 1, 1, 1),
        background_color=(0.18, 0.72, 0.35, 1),
        size=(sol_w, 30),
        pos=(sol_x, Window.height - 471),
    )
    self.btn_telefon.bind(on_press=self.telefon_tiklandi)
    self.add_widget(self.btn_telefon)

    # Sağ Üst Grup Tuşları
    sag_w = 122
    sag_x = Window.width - sag_w - 8
    self.btn_ev = Button(
        text="EV (1-5 ODA)",
        font_size="9.5sp",
        color=(1, 1, 1, 1),
        background_color=(0.45, 0.28, 0.12, 1),
        size=(sag_w, 32),
        pos=(sag_x, Window.height - 165),
    )
    self.btn_ev.bind(on_press=self.eve_git)
    self.add_widget(self.btn_ev)

    self.btn_oda_mutfak = Button(
        text="SONRAKİ ODA",
        font_size="9.5sp",
        color=(1, 1, 1, 1),
        background_color=(0.55, 0.25, 0.15, 1),
        size=(sag_w, 32),
        pos=(sag_x, Window.height - 201),
    )
    self.btn_oda_mutfak.bind(on_press=self.sonraki_odaya_git)
    self.add_widget(self.btn_oda_mutfak)

    self.btn_evden_cik = Button(
        text="EVDEN ÇIK",
        font_size="9.5sp",
        color=(1, 1, 1, 1),
        background_color=(0.72, 0.22, 0.14, 1),
        size=(sag_w, 32),
        pos=(sag_x, Window.height - 237),
    )
    self.btn_evden_cik.bind(on_press=self.evden_cik)
    self.add_widget(self.btn_evden_cik)

    self.btn_yakala = Button(
        text="NPC YAKALA",
        font_size="9.5sp",
        color=(1, 1, 1, 1),
        background_color=(0.12, 0.52, 0.3, 1),
        size=(sag_w, 32),
        pos=(sag_x, Window.height - 273),
    )
    self.btn_yakala.bind(on_press=self.npc_yakala)
    self.btn_yakala.opacity = 0
    self.btn_yakala.disabled = True
    self.add_widget(self.btn_yakala)

    # Sağ Alt Grup
    self.btn_zipla = Button(
        text="⬆ ZIPLA",
        font_size="10sp",
        color=(1, 1, 1, 1),
        background_color=(0.15, 0.62, 0.85, 1),
        size=(sag_w, 32),
        pos=(sag_x, 384),
    )
    self.btn_zipla.bind(on_press=self.zipla)
    self.add_widget(self.btn_zipla)

    self.btn_sola_bak = Button(
        text="◀ SOL (BİZİM EV)",
        font_size="8.5sp",
        color=(1, 1, 1, 1),
        background_color=(0.18, 0.36, 0.58, 1),
        size=(sag_w, 30),
        pos=(sag_x, 350),
    )
    self.btn_sola_bak.bind(on_press=self.sola_bak)
    self.add_widget(self.btn_sola_bak)

    self.btn_saga_bak = Button(
        text="SAĞ (KOMŞU EV) ▶",
        font_size="8.5sp",
        color=(1, 1, 1, 1),
        background_color=(0.56, 0.32, 0.14, 1),
        size=(sag_w, 30),
        pos=(sag_x, 318),
    )
    self.btn_saga_bak.bind(on_press=self.saga_bak)
    self.add_widget(self.btn_saga_bak)

    self.btn_oyna = Button(
        text="DORİTOS YEDİR\n(KITIR!)",
        font_size="8.5sp",
        color=(1, 1, 1, 1),
        background_color=(0.78, 0.38, 0.05, 1),
        size=(sag_w, 36),
        pos=(sag_x, 280),
    )
    self.btn_oyna.bind(on_press=self.doritosla_oyna)
    self.add_widget(self.btn_oyna)

    self.btn_kedi_mama = Button(
        text="🐱 MAMA VER",
        font_size="9sp",
        color=(1, 1, 1, 1),
        background_color=(0.82, 0.25, 0.48, 1),
        size=(sag_w, 30),
        pos=(sag_x, 248),
    )
    self.btn_kedi_mama.bind(on_press=self.kediye_mama_ver)
    self.add_widget(self.btn_kedi_mama)

    self.btn_saklan = Button(
        text="SAKLAN",
        font_size="10sp",
        color=(1, 1, 1, 1),
        background_color=(0.62, 0.34, 0.06, 1),
        size=(sag_w, 32),
        pos=(sag_x, 214),
    )
    self.btn_saklan.bind(on_press=self.saklan_toggle)
    self.add_widget(self.btn_saklan)

    # Bağlamsal Mekan Aksiyon Tuşu
    self.btn_mekan_islem = Button(
        text="🛒 MAMA AL (-200 💰)",
        font_size="9.5sp",
        color=(1, 1, 1, 1),
        background_color=(0.22, 0.58, 0.26, 1),
        size=(192, 34),
        pos=(Window.width / 2 - 96, 238),
    )
    self.btn_mekan_islem.bind(on_press=self.mekan_aksiyonu)
    self.btn_mekan_islem.opacity = 0
    self.btn_mekan_islem.disabled = True
    self.add_widget(self.btn_mekan_islem)

    # Masadan Al Tuşu
    self.btn_al = Button(
        text="MASADAN AL (100+20)",
        font_size="10sp",
        color=(1, 1, 1, 1),
        background_color=(0.35, 0.2, 0.58, 1),
        size=(146, 34),
        pos=(Window.width / 2 - 73, 198),
    )
    self.btn_al.bind(on_press=self.masadan_al)
    self.add_widget(self.btn_al)

    # --- KARE KARE ENVANTER (2x2 GRID) ---
    self.envanter_grid = GridLayout(
        cols=2,
        rows=2,
        spacing=6,
        padding=4,
        size_hint=(None, None),
        size=(156, 156),
        pos=(Window.width / 2 - 78, 36),
    )
    with self.envanter_grid.canvas.before:
      Color(0.08, 0.07, 0.06, 0.85)
      self._env_bg = Rectangle(
          pos=self.envanter_grid.pos, size=self.envanter_grid.size
      )
      Color(0.95, 0.72, 0.18, 0.9)
      self._env_border = Line(
          rectangle=(
              self.envanter_grid.x,
              self.envanter_grid.y,
              self.envanter_grid.width,
              self.envanter_grid.height,
          ),
          width=2,
      )

    def _env_kutu_ciz(instance, value):
      self._env_bg.pos = instance.pos
      self._env_bg.size = instance.size
      self._env_border.rectangle = (
          instance.x,
          instance.y,
          instance.width,
          instance.height,
      )

    self.envanter_grid.bind(pos=_env_kutu_ciz, size=_env_kutu_ciz)

    def _kare_slot(metin, renk, komut):
      b = Button(
          text=metin,
          font_size="9.5sp",
          halign="center",
          valign="middle",
          color=(1, 1, 1, 1),
          background_normal="",
          background_color=renk,
      )
      b.bind(size=lambda inst, val: setattr(inst, "text_size", val))
      b.bind(on_press=komut)
      return b

    self.btn_bomba = _kare_slot(
        "☢\nBOMBA\n0", (0.60, 0.12, 0.08, 1), self.bomba_kullan
    )
    self.btn_roket = _kare_slot(
        "🚀\nROKET\n0", (0.78, 0.28, 0.08, 1), self.roket_kullan
    )
    self.btn_su = _kare_slot(
        "💧\nSU\n0", (0.10, 0.42, 0.65, 1), self.su_kullan
    )
    self.btn_sosis_makine = _kare_slot(
        "🌭\nSOSİS\n0", (0.65, 0.16, 0.28, 1), self.sosis_makinesi_kullan
    )

    for slot in (
        self.btn_bomba,
        self.btn_roket,
        self.btn_su,
        self.btn_sosis_makine,
    ):
      self.envanter_grid.add_widget(slot)

    self.add_widget(self.envanter_grid)

    self.btn_kilit = Button(
        text="KAPIYI KİLİTLE!",
        font_size="18sp",
        color=(1, 1, 1, 1),
        background_color=(0.1, 0.55, 0.22, 1),
        size=(190, 76),
        pos=(Window.width / 2 - 95, Window.height / 2 - 155),
    )
    self.btn_kilit.bind(on_press=self.kapiyi_kilitle)
    self.btn_kilit.opacity = 0
    self.btn_kilit.disabled = True
    self.add_widget(self.btn_kilit)

    self.teslim_label = Label(
        text="",
        font_size="15sp",
        halign="center",
        valign="middle",
        color=(0.45, 1.0, 0.65, 1),
        size=(Window.width - 40, 48),
        pos=(20, Window.height - 106),
    )
    self.teslim_label.bind(size=self.teslim_label.setter("text_size"))
    self.teslim_label.opacity = 0
    self.add_widget(self.teslim_label)

    self.btn_baris_ac = Button(
        text="🕊 BARIŞ GÖRÜŞMESİ AÇ",
        font_size="12sp",
        color=(1, 1, 1, 1),
        background_color=(0.12, 0.56, 0.28, 1),
        size=(204, 50),
        pos=(Window.width / 2 - 210, Window.height / 2 - 155),
    )
    self.btn_baris_ac.bind(on_press=self.baris_gorusmesi_ac)
    self.btn_baris_ac.opacity = 0
    self.btn_baris_ac.disabled = True
    self.add_widget(self.btn_baris_ac)

    self.btn_reddet = Button(
        text="🕊 BARIŞTA KAL",
        font_size="12sp",
        color=(1, 1, 1, 1),
        background_color=(0.25, 0.45, 0.78, 1),
        size=(162, 50),
        pos=(Window.width / 2 + 6, Window.height / 2 - 155),
    )
    self.btn_reddet.bind(on_press=self.reddet_ve_buyut)
    self.btn_reddet.opacity = 0
    self.btn_reddet.disabled = True
    self.add_widget(self.btn_reddet)

    self.bitti_label = Label(
        text="",
        font_size="28sp",
        halign="center",
        valign="middle",
        color=(1.0, 0.92, 0.2, 1),
        size=(Window.width - 60, 120),
        pos=(30, Window.height / 2 + 25),
    )
    self.bitti_label.bind(size=self.bitti_label.setter("text_size"))
    self.add_widget(self.bitti_label)

    self.tekrar_btn = Button(
        text="TEKRAR OYNA",
        font_size="19sp",
        color=(1, 1, 1, 1),
        background_color=(0.75, 0.38, 0.05, 1),
        size=(230, 68),
        pos=(Window.width / 2 - 115, Window.height / 2 - 75),
    )
    self.tekrar_btn.bind(on_press=self.yeniden_baslat)
    self.tekrar_btn.opacity = 0
    self.tekrar_btn.disabled = True
    self.add_widget(self.tekrar_btn)

    self._oyun_widgetlari_goster(False)
    self._yerlesimi_guncelle()
    Clock.schedule_interval(self.guncelle, 1.0 / 60.0)

  def vertigo_tetikle(self, instance=None):
    if not self.oyun_basladi or self.oyun_bitti or self.kazandi:
      return
    self.vertigo_aktif = True
    self.vertigo_sure = 12.0
    self.vertigo_x = Window.width * 0.5
    self.vertigo_y = Window.height * 0.55
    self.vertigo_vx = random.choice([-280.0, 280.0])
    self.vertigo_vy = random.choice([-210.0, 210.0])
    self.skor += 200
    self._ses_cal(VERTIGO_SES_DOSYASI)
    self._altyazi_goster("🟡 VERTİGO! Sarı top oyuna girdi!", 3.5)
    self.mesaj_goster("🟡 Vertigo aktif! Sarı topa dokununca ses tekrar çalar.")

  def telefon_tiklandi(self, instance=None):
    if not self.oyun_basladi or self.oyun_bitti or self.kazandi:
      return
    # 1. Ses (Ses klasöründeki dosya adını buraya yazabilirsin)
    self._ses_cal("telefon_sesi.mp3")
    # 2. Alt yazı
    self._altyazi_goster("📱 Telefon çalıyor! Alo, Eymen konuşuyor!", 3.5)
    self.mesaj_goster("📱 Telefonu açtın!")
    # 3. Hareketlendirme (Yukarı zıplayıp geri iner)
    baslangic_y = self.btn_telefon.y
    anim = Animation(y=baslangic_y + 18, duration=0.12)
    anim += Animation(y=baslangic_y, duration=0.12)
    anim.start(self.btn_telefon)

  def _ses_cal(self, dosya_adi):
    kok = os.path.splitext(dosya_adi)[0]
    aday_isimler = [dosya_adi, f"{dosya_adi}.m4a", f"{kok}.mp3", f"{kok}.m4a"]
    base_dir = os.path.dirname(os.path.abspath(__file__))
    aday_klasorler = [
        "",
        "Ses/",
        os.path.join(base_dir, "Ses") + os.sep,
        "/storage/emulated/0/Ses/",
        "/sdcard/Ses/",
        "/sdcard/Download/",
        "/sdcard/Music/",
        "/sdcard/Recordings/",
    ]
    bulunan = None
    for isim in aday_isimler:
      for klasor in aday_klasorler:
        yol = klasor + isim
        if os.path.exists(yol):
          bulunan = yol
          break
      if bulunan:
        break
    if not bulunan:
      self.mesaj_goster(f"⚠ Ses bulunamadı: {dosya_adi}")
      return False
    try:
      if bulunan not in self.ses_cache:
        self.ses_cache[bulunan] = SoundLoader.load(bulunan)
      ses = self.ses_cache[bulunan]
      if ses:
        ses.stop()
        ses.play()
        return True
    except Exception:
      pass
    return False

  def _dut_dut_baslat(self):
    self._dut_durdur()
    self._dut_sayaci = 0
    self._dut_event = Clock.schedule_interval(self._tek_dut_dut, 0.65)

  def _tek_dut_dut(self, dt):
    if self.benzin > 0.0 and not self.benzin_uyarisi_aktif:
      self._dut_durdur()
      return
    calindi = False
    for aday in [
        "dut_dut.mp3.m4a",
        "dut_dut.m4a",
        "dut_dut.mp3",
        "tut_tut.mp3",
        "korna.mp3",
        "Polis arabasının sesi.m4a",
        "Polis arabasının sesi v2.m4a",
    ]:
      if self._ses_cal(aday):
        calindi = True
        break
    self._dut_sayaci += 1
    self._altyazi_goster(
        "🚗 DÜT DÜT! Benzin bitti! (Benzin doldurana kadar devam)", 2.5
    )
    if not calindi:
      self.mesaj_goster("⛽ DÜT DÜT! Benzinlikten benzin doldur!")

  def _dut_durdur(self):
    if self._dut_event is not None:
      self._dut_event.cancel()
      self._dut_event = None
    for anahtar, ses in list(self.ses_cache.items()):
      if ses and any(
          k in anahtar.lower()
          for k in ("dut_dut", "tut_tut", "korna", "polis")
      ):
        try:
          ses.stop()
        except Exception:
          pass

  def _kitir_sesi_cal(self):
    for ad in [
        "Doridos ses.mp3",
        "Doritos kıtır sesi.mp3",
        "Kıtır sesi.mp3",
        "Doritos kıtır sesi.m4a",
        "kitir.mp3",
    ]:
      if self._ses_cal(ad):
        break

  def _altyazi_goster(self, metin, sure=3.8):
    self.etkilesim_altyazi = metin
    self.etkilesim_altyazi_sure = sure

  def _saat_metni(self):
    saat = (self.oyun_dakika // 60) % 24
    dakika = self.oyun_dakika % 60
    return f"Gün {self.oyun_gun + 1} - {saat:02d}:{dakika:02d}"

  def _para_metni(self):
    return f"{int(self.para):,}".replace(",", ".")

  def _turku_dosyasini_yukle(self):
    yollar = [
        "degirmenci.mp3",
        "Ses/degirmenci.mp3",
        "/sdcard/Download/degirmenci.mp3",
        "/sdcard/Download/vidssave.com Değirmenci Dayı 48KBPS.mp3",
        "/sdcard/Download/vidssave.com Değirmenci Dayı 48KBPS (1).mp3",
        "/sdcard/Ses/degirmenci.mp3",
        "/sdcard/Ses/vidssave.com Değirmenci Dayı 48KBPS.mp3",
        "degirmenci.wav",
        "degirmenci.ogg",
        "muzik.mp3",
    ]
    for dosya in yollar:
      if os.path.exists(dosya):
        self.turku_ses = SoundLoader.load(dosya)
        if self.turku_ses:
          break

  def _ezan_dosyasini_yukle(self):
    for dosya in [
        "vidssave.com Ayasofya Camii - Segah Makamında Ezan (Akşam Vakti Ezanı) 48KBPS.mp3",
        "Ses/vidssave.com Ayasofya Camii - Segah Makamında Ezan (Akşam Vakti Ezanı) 48KBPS.mp3",
        "/sdcard/Ses/vidssave.com Ayasofya Camii - Segah Makamında Ezan (Akşam Vakti Ezanı) 48KBPS.mp3",
        "/sdcard/Download/vidssave.com Ayasofya Camii - Segah Makamında Ezan (Akşam Vakti Ezanı) 48KBPS.mp3",
        "ezan.mp3",
        "/sdcard/Download/ezan.mp3",
        "/sdcard/Ses/ezan.mp3",
        "ezan.wav",
        "ezan.ogg",
    ]:
      if os.path.exists(dosya):
        self.ezan_ses = SoundLoader.load(dosya)
        if self.ezan_ses:
          break

  def _sesli_ezan_baslat(self):
    self.ezan_sure = 18.0
    self.ezan_adim_sure = 0.0
    self.ezan_index = 0
    if not self.ezan_ses:
      self._ezan_dosyasini_yukle()
    if self.ezan_ses:
      try:
        self.ezan_ses.stop()
        self.ezan_ses.play()
      except Exception:
        pass
    metin = " ".join(EZAN_SATIRLARI)
    for cmd in [
        ["termux-tts-speak", metin],
        ["espeak-ng", "-v", "tr", metin],
        ["espeak", "-v", "tr", metin],
    ]:
      try:
        subprocess.Popen(
            cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )
        break
      except Exception:
        continue

  def _oyun_widgetlari_goster(self, goster):
    liste = [
        self.hud_label,
        self.boss_label,
        self.sans_label,
        self.bilgi_label,
        self.altyazi_label,
        self.btn_savas,
        self.btn_araba,
        self.btn_deyirmenci,
        self.btn_boss,
        self.btn_vertigo,
        self.btn_market,
        self.btn_okul,
        self.btn_banka,
        self.btn_benzinlik,
        self.btn_cami,
        self.btn_telefon,
        self.btn_ev,
        self.btn_oda_mutfak,
        self.btn_evden_cik,
        self.btn_zipla,
        self.btn_sola_bak,
        self.btn_saga_bak,
        self.btn_oyna,
        self.btn_kedi_mama,
        self.btn_al,
        self.envanter_grid,
        self.btn_bomba,
        self.btn_roket,
        self.btn_su,
        self.btn_sosis_makine,
        self.btn_saklan,
    ]
    for w in liste:
      w.opacity = 1 if goster else 0
      w.disabled = not goster
    if not goster:
      self.btn_mekan_islem.opacity = 0
      self.btn_mekan_islem.disabled = True
      self.btn_kilit.opacity = 0
      self.btn_kilit.disabled = True
      self.btn_yakala.opacity = 0
      self.btn_yakala.disabled = True

  def _secim_widgetlari_goster(self, goster):
    liste = [
        self.secim_baslik,
        self.btn_sec_doritos,
        self.btn_sec_dovmeli,
        self.btn_sec_gta5,
        self.btn_basla,
    ]
    for w in liste:
      w.opacity = 1 if goster else 0
      w.disabled = not goster

  def _teslim_secim_goster(self, goster):
    self.teslim_secimi_aktif = goster
    self.teslim_label.opacity = 1 if goster else 0
    self.btn_baris_ac.opacity = 1 if goster else 0
    self.btn_baris_ac.disabled = not goster
    self.btn_reddet.opacity = 1 if goster else 0
    self.btn_reddet.disabled = not goster

  def karakter_sec(self, kod):
    self.secili_karakter = kod
    isimler = {
        "DORITOS": "Seçim: DORİTOS OLARAK UYAN",
        "DOVMELI": "Seçim: EYMEN (DÖVMELİ KOL)",
        "GTA5": "Seçim: GTA 5 KARAKTERİ",
    }
    self.secim_baslik.text = isimler[kod]

  def oyunu_baslat(self, instance):
    self.oyun_basladi = True
    self.doritos_arkadas = True
    self._secim_widgetlari_goster(False)
    self._oyun_widgetlari_goster(True)
    self._yerlesimi_guncelle()
    self.vertigo_tetikle()
    self._ses_cal("Eymennin sesi.mp3")
    self._altyazi_goster(
        "Eymen: 'Vertigo ve sarı top oyunda, yatay mod açık!'", 3.8
    )
    self.mesaj_goster(
        "Eymen oyunda! Vertigo sarı topu aktif, kedi mama bekliyor!"
    )

  def mesaj_goster(self, yazi, sure=3.2):
    self.bilgi_mesaj = yazi
    self.bilgi_sure = sure

  def kediye_mama_ver(self, instance):
    if not self.oyun_basladi or self.oyun_bitti or self.kazandi:
      return
    self._ses_cal("Kedinin sesi.mp3")
    if self.kedi_mama_adet > 0:
      self.kedi_mama_adet -= 1
      self.kedi_ac = False
      self.kedi_kalp_sure = 4.0
      self.kedi_doydu_yazisi_sure = 4.0
      self.kedi_ziplama = 55.0
      self.skor += 300
      self._altyazi_goster(
          "Kedi: '♥♥♥ Tamamdır, bu kadar yeter! (Çok mutlu oldu)'", 4.5
      )
      self.mesaj_goster("🐱 Kedi mamasını yedi, kalpler çıkıyor! (+300 Skor)")
    else:
      self.kedi_ac = True
      self._altyazi_goster("Kedi: '(Acıktım, bana mama al.)'", 4.5)
      self.mesaj_goster(
          "🐱 Kedi: (Acıktım, bana mama al.) -> Markete gidip Cemal'den al!"
      )

  def savas_yukleme_baslat(self, instance):
    if not self.oyun_basladi or self.oyun_bitti or self.kazandi:
      return
    self._ses_cal("Polis arabasının sesi.mp3")
    self._dut_durdur()
    self.arabada_mi = False
    self.boss_aktif = False
    self.btn_araba.text = "🚗 ARABA BİN"
    self.btn_mekan_islem.opacity = 0
    self.btn_mekan_islem.disabled = True
    self.savas_yukleme = 0.0
    self.bolum = 20
    self._altyazi_goster("Eymen: 'Savaşa gidiyoruz!'", 3.0)
    self.mesaj_goster("Yükleniyor... Türkiye klon ordusu hazırlanıyor!")

  def _savas_baslat(self):
    self.bolum = 19
    self.savas_bizim_can = 10000
    self.savas_dusman_can = 7000
    self.savas_klon_sayisi = 6
    self.savas_dusman_sayisi = 6
    self.envanter_bomba = SAVAS_ENVANTER_ADET
    self.envanter_roket = SAVAS_ENVANTER_ADET
    self.envanter_su = SAVAS_ENVANTER_ADET
    self.envanter_sosis_makine = SAVAS_ENVANTER_ADET
    self.envanter_guncelle()
    self._ses_cal("Aksiyon sesi.mp3")
    self.mesaj_goster(
        "⚔ SAVAŞ BAŞLADI! Türkiye (10.000) vs İsrail & Irak (7.000)!",
        sure=4.5,
    )

  def _savas_hasar_ver(self, hasar, ad):
    if self.bolum != 19 or self.savas_dusman_can <= 0:
      return
    self.savas_dusman_can = max(0, self.savas_dusman_can - hasar)
    self.skor += hasar
    if self.savas_dusman_can > 0:
      self.savas_bizim_can = max(0, self.savas_bizim_can - 250)
      self.mesaj_goster(
          f"{ad} ateşlendi! Düşmana -{hasar} hasar! Bizden -250."
      )
    else:
      self.savas_dusman_sayisi = 0
      self.para += 5000
      self._ses_cal("Polis den kaçış zaferi sesi.mp3")
      self.mesaj_goster("🇹🇷 KAZANDIN! (+5.000 💰)", sure=5.0)

  def markete_git(self, instance):
    if not self.oyun_basladi or self.oyun_bitti or self.kazandi:
      return
    self.arabada_mi = False
    self.btn_araba.text = "🚗 ARABA BİN"
    self.bolum = 15
    self.komsu_evinde = False
    self.mutfak_altyazi_aktif = False
    self.marketci_cemal_konustu = True
    self.btn_mekan_islem.text = "🛒 KEDİ MAMASI AL (-200 💰)"
    self.btn_mekan_islem.opacity = 1
    self.btn_mekan_islem.disabled = False
    self._ses_cal("Marketci Kemal sesi.mp3")
    self._altyazi_goster(
        "Marketçi Cemal: 'Hoş geldin Eymen! Kedi maması ve Doritos taze!'", 4.5
    )
    self.mesaj_goster("🛒 Marketçi Cemal'desin! Mama alıp kediye yedirebilirsin.")

  def okula_git(self, instance):
    if not self.oyun_basladi or self.oyun_bitti or self.kazandi:
      return
    self.arabada_mi = False
    self.btn_araba.text = "🚗 ARABA BİN"
    self.bolum = 16
    self.komsu_evinde = False
    self.mutfak_altyazi_aktif = False
    self.btn_mekan_islem.text = "📚 DERSE GİR (+750 💰)"
    self.btn_mekan_islem.opacity = 1
    self.btn_mekan_islem.disabled = False
    self._ses_cal("Eymennin sesi 2.mp3")
    self._altyazi_goster("Eymen: 'Okula geldim, derse giriyorum!'", 3.5)
    self.mesaj_goster("🏫 Okula geldin! Derse girip para ve skor kazan!")

  def bankaya_git(self, instance):
    if not self.oyun_basladi or self.oyun_bitti or self.kazandi:
      return
    self.arabada_mi = False
    self.btn_araba.text = "🚗 ARABA BİN"
    self.bolum = 17
    self.komsu_evinde = False
    self.mutfak_altyazi_aktif = False
    self.btn_mekan_islem.text = "🏦 1.000 YATIR / ÇEK"
    self.btn_mekan_islem.opacity = 1
    self.btn_mekan_islem.disabled = False
    self._ses_cal("Dilekçe yazma sesi.mp3")
    self.mesaj_goster(
        f"🏦 Bankadasın! Kasa: {int(self.banka_bakiye):,} 💰".replace(",", ".")
    )

  def benzinlige_git(self, instance):
    if not self.oyun_basladi or self.oyun_bitti or self.kazandi:
      return
    self.arabada_mi = False
    self.btn_araba.text = "🚗 ARABA BİN"
    self.bolum = 18
    self.komsu_evinde = False
    self.mutfak_altyazi_aktif = False
    self.btn_mekan_islem.text = "⛽ BENZİN DOLDUR (-500)"
    self.btn_mekan_islem.opacity = 1
    self.btn_mekan_islem.disabled = False
    self._ses_cal("Polis arabasının sesi 2.mp3")
    self.mesaj_goster(
        f"⛽ Benzin İstasyonundasın! Mevcut benzin: %{int(self.benzin)}"
    )

  def mekan_aksiyonu(self, instance):
    if not self.oyun_basladi or self.oyun_bitti or self.kazandi:
      return
    if self.bolum == 15:
      if self.para >= 200:
        self.para -= 200
        self.kedi_mama_adet += 1
        self.skor += 150
        self._ses_cal("Marketci Kemal sesi 2.mp3")
        self._altyazi_goster(
            "Marketçi Cemal: 'Al bakalım Eymen, kedin çok sevinecek!' (-200 💰)",
            4.2,
        )
        self.mesaj_goster(
            f"🛒 Kedi maması aldın! (Elindeki mama: {self.kedi_mama_adet})"
        )
      else:
        self.mesaj_goster("💸 Mama için 200 💰 gerekli!")
    elif self.bolum == 16:
      self.para += 750
      self.skor += 400
      self.kol_sallanma += 1.2
      self._ses_cal("Eymennin sesi 3.mp3")
      self._altyazi_goster("Eymen: 'Dersi bitirdim, +750 lira kazandım!'", 3.5)
      self.mesaj_goster("🏫 Dersi tamamladın! +750 💰 ve +400 Skor kazandın!")
    elif self.bolum == 17:
      if self.para >= 1000:
        self.para -= 1000
        self.banka_bakiye += 1000
        self._ses_cal("Mahkeme sesi.mp3")
        self.mesaj_goster(
            "🏦 Bankaya 1.000 💰 yatırdın! Banka:"
            f" {int(self.banka_bakiye):,}".replace(",", ".")
        )
      elif self.banka_bakiye >= 1000:
        self.banka_bakiye -= 1000
        self.para += 1000
        self._ses_cal("Mahkeme sesi 2.mp3")
        self.mesaj_goster(
            "🏦 Bankadan 1.000 💰 çektin! Banka:"
            f" {int(self.banka_bakiye):,}".replace(",", ".")
        )
      else:
        self.mesaj_goster("🏦 Bankada veya elde yeterli bakiye yok!")
    elif self.bolum == 18:
      if self.para >= 500:
        self.para -= 500
        self.benzin = 100.0
        self.benzin_uyarisi_aktif = False
        self.yan_benzinlik_gorunur = False
        self._dut_durdur()
        self.skor += 180
        self._ses_cal("Sorgu sesi.mp3")
        self.mesaj_goster("⛽ Depo %100 fulledin! Yola devam! (-500 💰)")
      else:
        self.mesaj_goster("💸 Benzin için 500 💰 gerekli!")

  def sosisler_krali_baslat(self, instance=None):
    if not self.oyun_basladi or self.oyun_bitti or self.kazandi:
      return
    self.arabada_mi = False
    self.btn_araba.text = "🚗 ARABA BİN"
    self.btn_mekan_islem.opacity = 0
    self.btn_mekan_islem.disabled = True
    self.bolum = 14
    self.boss_aktif = True
    self.boss_max_can = 60
    self.boss_can = 60
    self.kedi_ekipte = True
    self.kedi_uyanik = True
    self.max_can = 550 * 11
    self.can = self.max_can
    self.envanter_bomba += CEPHANE_ADET
    self.envanter_roket += CEPHANE_ADET
    self.envanter_su += CEPHANE_ADET
    self.envanter_sosis_makine += CEPHANE_ADET
    self.envanter_guncelle()
    self._ses_cal("Aksiyon sesi.mp3")
    self._altyazi_goster("Haydi savaşa! Askerler hücum!", 4.0)
    self.mesaj_goster(
        "👑 SOSİSLER KRALI CAN %100 (60/60)! Silahlarla ve ekiple saldır!"
    )

  def _boss_hasar_ver(self, hasar, efekt_turu):
    if not self.boss_aktif or self.kazandi or self.oyun_bitti:
      return
    self.boss_can = max(0, self.boss_can - hasar)
    self.boss_sallanti = 1.0
    self.skor += hasar * 150
    self.para += hasar * 50
    if efekt_turu == "BOMBA":
      self.patlama_sure = 0.65
    elif efekt_turu == "ROKET":
      self.roket_efekt_sure = 0.65
    elif efekt_turu == "SU":
      self.su_efekt_sure = 0.65
    elif efekt_turu == "SOSIS":
      self.sosis_makine_efekt_sure = 0.65
    if self.boss_can <= 0:
      self._boss_zaferi()

  def _boss_zaferi(self):
    self.boss_aktif = False
    self.kazandi = True
    self.bolum = 2
    self.skor += 10_000
    self.para += 5000
    self.victory_bekleme_sayac = 1.4
    self.teslim_secimi_aktif = False
    self.baris_tamamlandi = False
    self._ses_cal("Sosisliyi alt edikden sonra sesi.mp3")
    self.bitti_label.text = "Victory is ours"
    self.tekrar_btn.opacity = 1
    self.tekrar_btn.disabled = False

  def _teslimiyet_yazisini_ac(self):
    self.bitti_label.text = ""
    self.teslim_label.text = "Sosisler Birleşik Krallığı'na teslim oldu"
    self._teslim_secim_goster(True)

  def baris_gorusmesi_ac(self, instance):
    self.baris_tamamlandi = True
    self.teslim_label.text = (
        "Sosisler: İşgalleri geri verdim. Al ülkesi teslim oldu ve pes etti."
    )
    self.bitti_label.text = "🕊 BARIŞ SAĞLANDI!"
    self.btn_baris_ac.opacity = 0
    self.btn_baris_ac.disabled = True
    self.btn_reddet.opacity = 0
    self.btn_reddet.disabled = True

  def reddet_ve_buyut(self, instance):
    self.baris_gorusmesi_ac(instance)

  def araba_toggle(self, instance):
    if not self.oyun_basladi or self.oyun_bitti or self.kazandi:
      return
    if not self.arabada_mi:
      if self.benzin <= 0.0:
        self.yan_benzinlik_gorunur = True
        self._dut_dut_baslat()
        self.mesaj_goster(
            "⛽ DÜT DÜT! Benzin bitti, yakın benzin istasyonu çıktı!"
        )
        return
      self.arabada_mi = True
      self.saklaniyor = False
      self.bolum = 12
      self.btn_mekan_islem.opacity = 0
      self.btn_mekan_islem.disabled = True
      self.btn_araba.text = "🚗 ARABADAN İN"
      self.diyalog_aktif = True
      self.diyalog_index = 0
      self.diyalog_sure = 4.5
      self.skor += 200
      self._ses_cal("Eymennin sesi.mp3")
      self.mesaj_goster(
          f"🚗 Arabaya bindin! Başlangıç: {self.araba_km:,} KM".replace(",", ".")
      )
    else:
      self.arabada_mi = False
      self.diyalog_aktif = False
      self._dut_durdur()
      self.bolum = 1
      self.btn_araba.text = "🚗 ARABA BİN"
      self.mesaj_goster("Arabadan indin.")

  def deyirmenci_muzik_ac(self, instance):
    if not self.oyun_basladi or self.oyun_bitti or self.kazandi:
      return
    self.deyirmenci_muzik_aktif = True
    self.turku_index = 0
    self.turku_sayac = 0.0
    self.skor += 250
    if self.turku_ses:
      try:
        self.turku_ses.stop()
        self.turku_ses.play()
      except Exception:
        pass
    soz = " ".join(DEYIRMENCI_SARKISI)
    for cmd in [
        ["termux-tts-speak", soz],
        ["espeak-ng", "-v", "tr", soz],
        ["espeak", "-v", "tr", soz],
    ]:
      try:
        subprocess.Popen(
            cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )
        break
      except Exception:
        continue
    self.mesaj_goster("🎵 Değirmenci Dayı müziği açıldı!")

  def zipla(self, instance):
    if not self.oyun_basladi or self.oyun_bitti or self.kazandi:
      return
    if not self.havada_mi and not self.saklaniyor:
      self.havada_mi = True
      self.ziplama_hiz = 520.0
      self.kol_sallanma += 0.8
      self.skor += 15
      self._ses_cal("Eymennin sesi.mp3")
      self._altyazi_goster("Eymen: 'Zıpladım!'", 1.8)

  def sola_bak(self, instance):
    if not self.oyun_basladi or self.oyun_bitti or self.kazandi:
      return
    self.bakis_yonu = max(-1.0, self.bakis_yonu - 0.5)
    self.komsu_evinde = False
    if self.bakis_yonu <= -0.5:
      self.mesaj_goster(
          "◀ SOLA BAKTIN: BİZİM EV göründü! Joystick'i YUKARI iterek eve gir!"
      )
    else:
      self.mesaj_goster("◀ Ortaya döndün.")

  def saga_bak(self, instance):
    if not self.oyun_basladi or self.oyun_bitti or self.kazandi:
      return
    self.bakis_yonu = min(1.0, self.bakis_yonu + 0.5)
    if self.bakis_yonu >= 0.5:
      self.mesaj_goster(
          "SAĞA BAKTIN: KOMŞUNUN EVİ göründü! Joystick'i YUKARI iterek gir! ▶"
      )
    else:
      self.mesaj_goster("Ortaya döndün. ▶")

  def _odaya_gir(self, oda_kod):
    self.arabada_mi = False
    self.btn_araba.text = "🚗 ARABA BİN"
    self.bolum = oda_kod
    self.saklaniyor = False
    self.ev_x = 0.0
    self.ev_z = 0.0
    self.oda_adim_sayac = 0.0
    self.skor += 140
    if oda_kod == 7:
      self.mutfak_altyazi_aktif = True
      self.mutfak_altyazi_index = 0
      self.mutfak_altyazi_sure = 4.2
      self.mesaj_goster("2/5 Mutfak: Annen soğan doğrayor, Doritos hazır!")
    else:
      self.mutfak_altyazi_aktif = False
      self.mesaj_goster(f"{ODA_ADLARI[oda_kod]} odasına geçtin!")

  def sonraki_odaya_git(self, instance):
    if not self.oyun_basladi or self.oyun_bitti or self.kazandi:
      return
    if self.bolum in ODA_SIRASI:
      idx = ODA_SIRASI.index(self.bolum)
      if idx + 1 < len(ODA_SIRASI):
        self._odaya_gir(ODA_SIRASI[idx + 1])
      else:
        self.evden_cik(None)
    else:
      self._odaya_gir(6)

  def evden_cik(self, instance):
    if not self.oyun_basladi or self.oyun_bitti or self.kazandi:
      return
    self.arabada_mi = False
    self.btn_araba.text = "🚗 ARABA BİN"
    self.turbo_oda_modu = False
    self.mutfak_altyazi_aktif = False
    self.saklaniyor = False
    self.komsu_evinde = False
    self.bolum = 1
    self.ilerleme = 100.0
    self.skor += 350
    self._altyazi_goster("Eymen: 'Evden çıktım, dışarıdayım!'", 3.0)
    self.mesaj_goster("Evden çıktın! Dışarıdasın.")

  def camiye_git(self, instance):
    if not self.oyun_basladi or self.oyun_bitti or self.kazandi:
      return
    self.arabada_mi = False
    self.btn_araba.text = "🚗 ARABA BİN"
    self.turbo_oda_modu = False
    self.komsu_evinde = False
    self.bolum = 5
    self.mutfak_altyazi_aktif = False
    self.saklaniyor = False
    self.cips_mesafe = 0.45
    self.skor += 150
    self._sesli_ezan_baslat()
    self._altyazi_goster(f"Ezan: {EZAN_SATIRLARI[0]}", 3.5)
    self.mesaj_goster(f"Camiye geldin! {EZAN_SATIRLARI[0]}", sure=3.2)

  def eve_git(self, instance):
    if not self.oyun_basladi or self.oyun_bitti or self.kazandi:
      return
    self.komsu_evinde = False
    self._odaya_gir(6)

  def doritosla_oyna(self, instance):
    if not self.oyun_basladi or self.oyun_bitti or self.kazandi:
      return
    self._kitir_sesi_cal()
    self._ses_cal("Kedinin sesi.mp3")
    sans = random.choice([100, 50, 0, 75, 25])
    self.doritos_yeme_sansi = sans
    self.sans_label.text = f"DORİTOS YEME ŞANSI: %{sans}"
    self.doritos_hamle_efekt = 1.0
    self.kedi_ziplama = 55.0
    self.kedi_uyanik = True

    if self.boss_aktif:
      self._boss_hasar_ver(5, "SOSIS")
      self._altyazi_goster("Doritos: 'KITIR KITIR! Sosisler Kralı'na daldım!'")
      return

    yedi_mi = sans == 100 or (sans > 0 and random.randint(1, 100) <= sans)
    if yedi_mi:
      self.kedi_yendi_sayac += 1
      self.kedi_mesafe = 0.95
      self.kedi_x = random.choice([-0.45, 0.45])
      self.skor += 260
      self.para += 100
      self.can = min(self.max_can, self.can + 15)
      self.sans_label.color = (0.25, 1.0, 0.55, 1)
      self._altyazi_goster("Doritos: 'KITIR! KITIR! (Çok lezzetli!)'")
      self.mesaj_goster(f"%{sans} şans tuttu! KITIR KITIR! (+100 💰)")
    else:
      self.kedi_mesafe = max(0.18, self.kedi_mesafe - 0.25)
      self.skor += 40
      self.sans_label.color = (1.0, 0.35, 0.25, 1)
      self._altyazi_goster("Kedi: '(Acıktım, bana mama al.)'")
      self.mesaj_goster(
          f"%{sans} şans tutmadı! Kedi: (Acıktım, bana mama al.)"
      )

  def yeni_npc_getir(self):
    self.npc_aktif = True
    self.npc_x = random.choice([-0.55, 0.55])
    self.npc_mesafe = 0.95
    self.npc_can = 2
    self.btn_yakala.opacity = 1
    self.btn_yakala.disabled = False

  def npc_yakala(self, instance):
    if not self.npc_aktif or self.oyun_bitti or self.kazandi:
      return
    self.npc_can -= 2
    self.skor += 200
    self.para += 250
    if self.npc_can <= 0:
      self.npc_yakalandi += 1
      self.npc_aktif = False
      self.btn_yakala.opacity = 0
      self.btn_yakala.disabled = True
      self.mesaj_goster("DORİTOS İLE NPC'Yİ YAKALADIN! (+250 💰)")

  def masadan_al(self, instance):
    if self.oyun_bitti or self.kazandi or self.bolum != 0:
      return
    alindi = False
    if self.masa_bomba_var:
      self.envanter_bomba += 100
      self.masa_bomba_var = False
      alindi = True
    if self.masa_su_var:
      self.envanter_su += 20
      self.masa_su_var = False
      alindi = True
    if alindi:
      self.mesaj_goster("Masadan 100 Nükleer Bomba ve 20 Su Şişesi aldın!")
      self.btn_al.opacity = 0
      self.btn_al.disabled = True
      self.envanter_guncelle()

  def bomba_kullan(self, instance):
    if not self.oyun_basladi or self.oyun_bitti or self.kazandi:
      return
    if self.envanter_bomba > 0:
      self.envanter_bomba -= 1
      self.patlama_sure = 0.7
      self.skor += 300
      self._ses_cal("Aksiyon sesi.mp3")
      if self.bolum == 19:
        self._savas_hasar_ver(600, "Bomba")
      elif self.boss_aktif:
        self._boss_hasar_ver(15, "BOMBA")
      elif self.npc_aktif:
        self.npc_can = 0
        self.npc_aktif = False
        self.npc_yakalandi += 1
        self.btn_yakala.opacity = 0
        self.btn_yakala.disabled = True
        self.mesaj_goster("Nükleer Bomba NPC'yi uçurdu ve yakaladın!")
      self.envanter_guncelle()

  def roket_kullan(self, instance):
    if not self.oyun_basladi or self.oyun_bitti or self.kazandi:
      return
    if self.envanter_roket > 0:
      self.envanter_roket -= 1
      self.skor += 250
      self.roket_efekt_sure = 0.55
      self._ses_cal("Aksiyon sesi.mp3")
      if self.bolum == 19:
        self._savas_hasar_ver(1500, "🚀 ROKETATAR (EN GÜÇLÜ)")
      elif self.boss_aktif:
        self._boss_hasar_ver(12, "ROKET")
      else:
        self.mesaj_goster("🚀 Roketatar ateşlendi!")
      self.envanter_guncelle()

  def su_kullan(self, instance):
    if not self.oyun_basladi or self.oyun_bitti or self.kazandi:
      return
    if self.envanter_su > 0:
      self.envanter_su -= 1
      self.su_efekt_sure = 0.5
      self.skor += 150
      self.kedi_ziplama = 40.0
      if self.bolum == 19:
        self._savas_hasar_ver(350, "Su Şişesi")
      elif self.boss_aktif:
        self._boss_hasar_ver(8, "SU")
      else:
        self.mesaj_goster("ŞPLAS! Su şişesi fırlatıldı!")
      self.envanter_guncelle()

  def sosis_makinesi_kullan(self, instance):
    if not self.oyun_basladi or self.oyun_bitti or self.kazandi:
      return
    if self.envanter_sosis_makine > 0:
      self.envanter_sosis_makine -= 1
      self.skor += 220
      self.sosis_makine_efekt_sure = 0.5
      if self.bolum == 19:
        if self.savas_klon_sayisi < 12:
          self.savas_klon_sayisi += 1
        self._savas_hasar_ver(500, "Klon + Sosis Makinesi")
      elif self.boss_aktif:
        self._boss_hasar_ver(10, "SOSIS")
      else:
        self.mesaj_goster("🌭 Sosis Alma Makinesi devreye girdi!")
      self.envanter_guncelle()

  def envanter_guncelle(self):
    self.btn_bomba.text = f"☢\nBOMBA\n{self.envanter_bomba}"
    self.btn_roket.text = f"🚀\nROKET\n{self.envanter_roket}"
    self.btn_su.text = f"💧\nSU\n{self.envanter_su}"
    self.btn_sosis_makine.text = f"🌭\nSOSİS\n{self.envanter_sosis_makine}"

  def on_touch_down(self, touch):
    if not self.oyun_basladi or self.oyun_bitti:
      return super().on_touch_down(touch)
    if self.kazandi and not self.teslim_secimi_aktif:
      return super().on_touch_down(touch)

    if self.vertigo_aktif:
      if (
          math.hypot(touch.x - self.vertigo_x, touch.y - self.vertigo_y)
          <= self.vertigo_r + 18
      ):
        self.vertigo_vx = random.choice([-320.0, 320.0])
        self.vertigo_vy = random.choice([-250.0, 250.0])
        self.skor += 100
        self._ses_cal(VERTIGO_SES_DOSYASI)
        self.mesaj_goster("🟡 Vertigo topuna dokundun! Ses çaldı!")
        return True

    mesafe = math.hypot(
        touch.x - self.joy_merkez_x, touch.y - self.joy_merkez_y
    )
    if mesafe <= self.joy_dis_r + 75:
      self.joy_aktif = True
      self.joystick_hareket(touch.x, touch.y)
      return True
    return super().on_touch_down(touch)

  def on_touch_move(self, touch):
    if self.oyun_basladi and self.joy_aktif and not self.oyun_bitti:
      self.joystick_hareket(touch.x, touch.y)
      return True
    return super().on_touch_move(touch)

  def on_touch_up(self, touch):
    if self.joy_aktif:
      self.joy_aktif = False
      self.joy_x = self.joy_merkez_x
      self.joy_y = self.joy_merkez_y
      self.yon_x = 0.0
      self.yon_y = 0.0
      return True
    return super().on_touch_up(touch)

  def joystick_hareket(self, tx, ty):
    dx = tx - self.joy_merkez_x
    dy = ty - self.joy_merkez_y
    mesafe = math.hypot(dx, dy)
    if mesafe > self.joy_dis_r:
      dx = (dx / mesafe) * self.joy_dis_r
      dy = (dy / mesafe) * self.joy_dis_r
    self.joy_x = self.joy_merkez_x + dx
    self.joy_y = self.joy_merkez_y + dy
    self.yon_x = dx / self.joy_dis_r
    self.yon_y = dy / self.joy_dis_r

  def saklan_toggle(self, instance):
    if self.oyun_bitti or self.kazandi or self.bolum not in [0, 11]:
      return
    if not self.saklaniyor and self.nefes > 10:
      self.saklaniyor = True
      self.havada_mi = False
      self.ziplama_y = 0.0
      self.btn_saklan.text = "ÇIK"
      self.btn_saklan.background_color = (0.12, 0.52, 0.25, 1)
    else:
      self.saklaniyor = False
      self.btn_saklan.text = "SAKLAN"
      self.btn_saklan.background_color = (0.62, 0.34, 0.06, 1)

  def kapiyi_kilitle(self, instance):
    self.kazandi = True
    self.bolum = 2
    self.para += 1500
    self.btn_kilit.opacity = 0
    self.btn_kilit.disabled = True
    self.victory_bekleme_sayac = 1.4
    self.teslim_secimi_aktif = False
    self.baris_tamamlandi = False
    self.bitti_label.text = "Victory is ours"
    self.tekrar_btn.opacity = 1
    self.tekrar_btn.disabled = False

  def _yerlesimi_guncelle(self):
    w, h = Window.width, Window.height
    sol_w = min(118, max(96, w * 0.18))
    sag_w = min(124, max(100, w * 0.19))
    sol_x = 8
    sag_x = w - sag_w - 8

    # Seçim ekranı tuşları (ekrana sığacak şekilde)
    self.secim_baslik.size = (w - 40, 52)
    self.secim_baslik.pos = (20, h * 0.75)
    self.btn_sec_doritos.size = (min(280, w - 60), 54)
    self.btn_sec_doritos.pos = (w / 2 - self.btn_sec_doritos.width / 2, h * 0.59)
    self.btn_sec_dovmeli.size = (min(280, w - 60), 54)
    self.btn_sec_dovmeli.pos = (w / 2 - self.btn_sec_dovmeli.width / 2, h * 0.47)
    self.btn_sec_gta5.size = (min(280, w - 60), 54)
    self.btn_sec_gta5.pos = (w / 2 - self.btn_sec_gta5.width / 2, h * 0.35)
    self.btn_basla.size = (min(250, w - 80), 64)
    self.btn_basla.pos = (w / 2 - self.btn_basla.width / 2, h * 0.17)

    # Üst HUD
    self.hud_label.size = (w - 24, 24)
    self.hud_label.pos = (12, h - 28)
    self.boss_label.size = (w - 24, 22)
    self.boss_label.pos = (12, h - 50)
    self.sans_label.size = (w - 24, 20)
    self.sans_label.pos = (12, h - 70)

    orta_w = max(120, w - (sol_w + sag_w + 28))
    orta_x = sol_x + sol_w + 6
    self.bilgi_label.size = (orta_w, 34)
    self.bilgi_label.pos = (orta_x, h - 108)
    self.teslim_label.size = (w - 40, 52)
    self.teslim_label.pos = (20, h - 106)
    self.altyazi_label.size = (orta_w, 60)
    self.altyazi_label.pos = (orta_x, 224)

    # Sol grup tuşları (üstten aşağıya çakışmadan)
    sol_tuslar = [
        (self.btn_savas, 30),
        (self.btn_araba, 30),
        (self.btn_deyirmenci, 30),
        (self.btn_boss, 30),
        (self.btn_vertigo, 30),
        (self.btn_market, 30),
        (self.btn_okul, 30),
        (self.btn_banka, 30),
        (self.btn_benzinlik, 30),
        (self.btn_cami, 30),
        (self.btn_telefon, 30),
    ]
    y_sol = h - 108
    for btn, yuk in sol_tuslar:
      y_sol -= yuk + 4
      btn.size = (sol_w, yuk)
      btn.pos = (sol_x, y_sol)

    # Sağ üst grup tuşları
    sag_ust = [
        (self.btn_ev, 32),
        (self.btn_oda_mutfak, 32),
        (self.btn_evden_cik, 32),
        (self.btn_yakala, 32),
    ]
    y_sag_ust = h - 112
    for btn, yuk in sag_ust:
      y_sag_ust -= yuk + 4
      btn.size = (sag_w, yuk)
      btn.pos = (sag_x, y_sag_ust)

    # Sağ alt grup tuşları (alttan yukarıya)
    sag_alt = [
        (self.btn_saklan, 32),
        (self.btn_kedi_mama, 30),
        (self.btn_oyna, 36),
        (self.btn_saga_bak, 30),
        (self.btn_sola_bak, 30),
        (self.btn_zipla, 32),
    ]
    y_sag_alt = 18
    for btn, yuk in sag_alt:
      btn.size = (sag_w, yuk)
      btn.pos = (sag_x, y_sag_alt)
      y_sag_alt += yuk + 4

    # Joystick sol altta sabit & güvenli
    self.joy_merkez_x = max(92, sol_x + sol_w * 0.5 + 16)
    self.joy_merkez_y = 112
    if not self.joy_aktif:
      self.joy_x = self.joy_merkez_x
      self.joy_y = self.joy_merkez_y

    # Orta envanter ve aksiyon tuşları
    self.envanter_grid.pos = (w / 2 - self.envanter_grid.width / 2, 16)
    self.btn_al.pos = (w / 2 - 73, 178)
    self.btn_mekan_islem.pos = (w / 2 - 96, 218)
    self.btn_kilit.pos = (w / 2 - 95, h / 2 - 155)

    self.btn_baris_ac.pos = (w / 2 - 210, h / 2 - 155)
    self.btn_reddet.pos = (w / 2 + 6, h / 2 - 155)
    self.bitti_label.pos = (30, h / 2 + 25)
    self.bitti_label.size = (w - 60, 120)
    self.tekrar_btn.pos = (w / 2 - 115, h / 2 - 75)

  def guncelle(self, dt):
    if not self.oyun_basladi:
      self._yerlesimi_guncelle()
      self.ciz()
      return

    if self.vertigo_aktif:
      self.vertigo_sure -= dt
      self.vertigo_x += self.vertigo_vx * dt
      self.vertigo_y += self.vertigo_vy * dt
      if self.vertigo_x - self.vertigo_r < 128:
        self.vertigo_x = 128 + self.vertigo_r
        self.vertigo_vx *= -1
      elif self.vertigo_x + self.vertigo_r > self.width - 130:
        self.vertigo_x = self.width - 130 - self.vertigo_r
        self.vertigo_vx *= -1
      if self.vertigo_y - self.vertigo_r < 190:
        self.vertigo_y = 190 + self.vertigo_r
        self.vertigo_vy *= -1
      elif self.vertigo_y + self.vertigo_r > self.height - 90:
        self.vertigo_y = self.height - 90 - self.vertigo_r
        self.vertigo_vy *= -1
      if self.vertigo_sure <= 0:
        self.vertigo_aktif = False

    if self.bolum == 20:
      self.savas_yukleme += dt * 48.0
      self._yerlesimi_guncelle()
      self.bilgi_label.text = (
          f"YÜKLENİYOR... %{min(100, int(self.savas_yukleme))}"
      )
      if self.savas_yukleme >= 100.0:
        self._savas_baslat()
      self.ciz()
      return

    if (
        self.kazandi
        and not self.baris_tamamlandi
        and self.victory_bekleme_sayac > 0
    ):
      self.victory_bekleme_sayac -= dt
      if self.victory_bekleme_sayac <= 0:
        self._teslimiyet_yazisini_ac()

    if self.oyun_bitti or self.kazandi:
      self._yerlesimi_guncelle()
      self.ciz()
      return

    self.saat_sayac += dt
    if self.saat_sayac >= 2.0:
      self.saat_sayac -= 2.0
      self.oyun_dakika += 1
      if self.oyun_dakika >= 24 * 60:
        self.oyun_dakika = 0
        self.oyun_gun += 1
        if self.oyun_gun >= 2 and not self.yaratici_geldi:
          self.yaratici_geldi = True
          self._altyazi_goster(
              "✨ YARATICI OYUNA GELDİ! (2 gün geçti, hoş geldin Yaratıcı!)",
              6.0,
          )   
          self.mesaj_goster("✨ 2 gün geçti! Yaratıcı oyuna katıldı!")
 
    if self.kedi_kalp_sure > 0:
      self.kedi_kalp_sure -= dt
    if self.kedi_doydu_yazisi_sure > 0:
      self.kedi_doydu_yazisi_sure -= dt
    if self.etkilesim_altyazi_sure > 0:
      self.etkilesim_altyazi_sure -= dt

    anim_carpan = 11.0 if self.boss_aktif else 1.0

    if self.havada_mi:
      self.ziplama_y += self.ziplama_hiz * dt
      self.ziplama_hiz -= 1350.0 * dt
      if self.ziplama_y <= 0.0:
        self.ziplama_y = 0.0
        self.ziplama_hiz = 0.0
        self.havada_mi = False

    if self.kedi_ziplama > 0:
      self.kedi_ziplama = max(
          0.0, self.kedi_ziplama - 140.0 * anim_carpan * dt
      )
    if self.patlama_sure > 0:
      self.patlama_sure -= dt
    if self.roket_efekt_sure > 0:
      self.roket_efekt_sure -= dt
    if self.su_efekt_sure > 0:
      self.su_efekt_sure -= dt
    if self.sosis_makine_efekt_sure > 0:
      self.sosis_makine_efekt_sure -= dt
    if self.boss_sallanti > 0:
      self.boss_sallanti = max(
          0.0, self.boss_sallanti - dt * 2.5 * anim_carpan
      )
    if self.doritos_hamle_efekt > 0:
      self.doritos_hamle_efekt = max(
          0.0, self.doritos_hamle_efekt - dt * 1.8 * anim_carpan
      )

    if not self.saklaniyor and self.bolum != 4:
      dunya_hiz = 220.0
      self.dunya_x = max(
          -self.dunya_sinir,
          min(self.dunya_sinir, self.dunya_x + self.yon_x * dt * dunya_hiz),
      )
      self.dunya_y = max(
          -self.dunya_sinir,
          min(self.dunya_sinir, self.dunya_y + self.yon_y * dt * dunya_hiz),
      )

    if self.arabada_mi:
      self.araba_hiz = self.yon_x * 2.2 + self.yon_y * 1.4
      self.araba_x = max(
          -1.0, min(1.0, self.araba_x + self.yon_x * dt * 2.1)
      )
      self.teker_aci += dt * (5.0 + abs(self.araba_hiz) * 18.0)

      aktif_surus = abs(self.yon_x) > 0.08 or abs(self.yon_y) > 0.08
      if aktif_surus:
        if self.benzin > 0.0:
          self.benzin = max(
              0.0, self.benzin - dt * (100.0 / self.benzin_bitme_suresi)
          )
          if self.benzin <= 0.0:
            self.arabada_mi = False
            self.bolum = 1
            self.btn_araba.text = "🚗 ARABA BİN"
            self.benzin_uyarisi_aktif = True
            self.yan_benzinlik_gorunur = True
            self._dut_dut_baslat()
            self.mesaj_goster(
                "⛽ DÜT DÜT! Benzin bitti! Yakında benzin istasyonu çıktı!",
                sure=6.0,
            )

        if self.arabada_mi and self.araba_km < self.aktif_max_km:
          surus_gucu = abs(self.yon_x) + abs(self.yon_y)
          artis_hizi = 100.0 * (0.5 + surus_gucu)
          self.araba_km_birikim += dt * artis_hizi
          eklenen = int(self.araba_km_birikim)
          if eklenen > 0:
            self.araba_km_birikim -= eklenen
            self.araba_km = min(self.aktif_max_km, self.araba_km + eklenen)

      if self.diyalog_aktif:
        self.diyalog_sure -= dt
        if self.diyalog_sure <= 0:
          self.diyalog_index += 1
          if self.diyalog_index < len(ARABA_DIYALOGLARI):
            self.diyalog_sure = 4.5
          else:
            self.diyalog_aktif = False

    if self.deyirmenci_muzik_aktif:
      self.turku_sayac += dt
      if self.turku_sayac >= 3.2:
        self.turku_sayac = 0.0
        self.turku_index = (self.turku_index + 1) % len(DEYIRMENCI_SARKISI)

    if self.ezan_sure > 0:
      self.ezan_sure -= dt
      self.ezan_adim_sure += dt
      if self.ezan_adim_sure >= 2.8:
        self.ezan_adim_sure = 0.0
        self.ezan_index = (self.ezan_index + 1) % len(EZAN_SATIRLARI)
        self.mesaj_goster(f"Ezan: {EZAN_SATIRLARI[self.ezan_index]}", sure=2.8)

    if self.etkilesim_altyazi_sure > 0 and self.etkilesim_altyazi:
      self.altyazi_label.text = self.etkilesim_altyazi
    elif self.bolum == 19:
      self.altyazi_label.text = (
          f"🇹🇷 TÜRKİYE: {self.savas_bizim_can}  |  İSRAİL & IRAK:"
          f" {self.savas_dusman_can}"
      )
    elif self.boss_aktif:
      self.altyazi_label.text = "Haydi savaşa! Askerler hücum!"
    elif self.deyirmenci_muzik_aktif:
      self.altyazi_label.text = DEYIRMENCI_SARKISI[self.turku_index]
    elif self.diyalog_aktif:
      self.altyazi_label.text = ARABA_DIYALOGLARI[self.diyalog_index]
    elif self.mutfak_altyazi_aktif and self.bolum == 7:
      self.mutfak_altyazi_sure -= dt
      self.altyazi_label.text = MUTFAK_ALTYAZILARI[self.mutfak_altyazi_index]
      if self.mutfak_altyazi_sure <= 0:
        self.mutfak_altyazi_index = (self.mutfak_altyazi_index + 1) % len(
            MUTFAK_ALTYAZILARI
        )
        self.mutfak_altyazi_sure = 4.2
    else:
      self.altyazi_label.text = ""

    if self.bilgi_sure > 0:
      self.bilgi_sure -= dt
      self.bilgi_label.text = self.bilgi_mesaj
    else:
      self.bilgi_label.text = ""

    self._yerlesimi_guncelle()

    hiz = math.hypot(self.yon_x, self.yon_y)
    if not self.saklaniyor and self.bolum != 4:
      self.oyuncu_x = max(
          -1.0, min(1.0, self.oyuncu_x + self.yon_x * dt * 2.8)
      )
      self.kol_sallanma += dt * (4.0 + hiz * 11.0) * anim_carpan
      if self.yon_y > 0.1 and self.bolum in [0, 1]:
        self.ilerleme = min(100.0, self.ilerleme + dt * (30.0 * self.yon_y))
    else:
      self.kol_sallanma += dt * 1.8 * anim_carpan

    self.kalp_atisi += (
        dt * (7.5 if self.kedi_mesafe < 0.35 else 3.5) * anim_carpan
    )
    self.para_birikim += dt * (25.0 + hiz * 35.0)
    if self.para_birikim >= 1.0:
      ek_para = int(self.para_birikim)
      self.para_birikim -= ek_para
      self.para += ek_para

    hedef_arkadas_x = max(-0.8, min(0.8, self.oyuncu_x - 0.25))
    self.cips_x += (hedef_arkadas_x - self.cips_x) * dt * 3.5
    self.cips_mesafe = 0.42
    self.skor += dt * (15 + hiz * 12)

    km_yazi = f"{self.araba_km:,}".replace(",", ".")
    self.hud_label.text = (
        f"🕒 {self._saat_metni()} | 💰 {self._para_metni()} | {km_yazi} KM |"
        f" Can: {self.can} | Skor: {int(self.skor)}"
    )   
    banka_yazi = f"{int(self.banka_bakiye):,}".replace(",", ".")
    kedi_durum = "DOYDU ♥" if not self.kedi_ac else "ACIKTI!"
    istasyon_not = " | ⛽ İSTASYON YAKINDA!" if self.yan_benzinlik_gorunur else ""
    vertigo_not = " | 🟡 VERTİGO" if self.vertigo_aktif else ""
    self.boss_label.color = (1.0, 0.72, 0.2, 1)
    self.boss_label.text = (
        f"BANKA: {banka_yazi} 💰 | BENZİN: %{self.benzin:.2f} | MAMA:"
        f" {self.kedi_mama_adet} | KEDİ: {kedi_durum}{istasyon_not}{vertigo_not}"
    )
    self.ciz()

  def yeniden_baslat(self, instance):
    self._dut_durdur()
    self.oyun_basladi = False
    self.vertigo_aktif = False
    self._oyun_widgetlari_goster(False)
    self._secim_widgetlari_goster(True)
    self._teslim_secim_goster(False)
    self.oyun_gun = 0
    self.yaratici_geldi = False
    self.kedi_mama_adet = 0
    self.kedi_ac = True
    self.kedi_kalp_sure = 0.0
    self.para = 2500
    self.banka_bakiye = 5000
    self.benzin = 100.0
    self.benzin_uyarisi_aktif = False
    self.yan_benzinlik_gorunur = False
    self.araba_km = 0
    self.araba_km_birikim = 0.0
    self.bolum = 0
    self.arabada_mi = False
    self.bitti_label.text = ""
    self.tekrar_btn.opacity = 0
    self.tekrar_btn.disabled = True
    self._yerlesimi_guncelle()

  def _ciz_harita(self, w, h):
    mw, mh = 152, 82
    mx = w / 2 - mw / 2
    my = h - 164
    Color(0.07, 0.13, 0.09, 0.90)
    Rectangle(pos=(mx, my), size=(mw, mh))
    Color(0.35, 0.80, 0.48, 0.95)
    Line(rectangle=(mx, my, mw, mh), width=1.6)
    Line(
        points=[mx + 8, my + mh * 0.5, mx + mw - 8, my + mh * 0.5], width=1.2
    )
    Line(
        points=[mx + mw * 0.5, my + 6, mx + mw * 0.5, my + mh - 6], width=1.2
    )

    def to_map(wx, wy):
      nx = (wx / self.dunya_sinir) * (mw * 0.44)
      ny = (wy / self.dunya_sinir) * (mh * 0.42)
      return mx + mw / 2 + nx, my + mh / 2 + ny

    if self.yan_benzinlik_gorunur:
      bx, by = to_map(self.dunya_sinir * 0.55, 0.0)
      Color(1.0, 0.25, 0.15, 1)
      Rectangle(pos=(bx - 6, by - 6), size=(12, 12))

    px, py = to_map(self.dunya_x, self.dunya_y)
    if self.arabada_mi:
      Color(1.0, 0.22, 0.18, 1)
      Rectangle(pos=(px - 6, py - 4), size=(12, 8))
    else:
      Color(0.2, 1.0, 0.45, 1)
      Ellipse(pos=(px - 5, py - 5), size=(10, 10))

  def _ciz_kalp(self, hx, hy, boyut):
    Color(1.0, 0.15, 0.35, 0.95)
    Ellipse(pos=(hx - boyut, hy), size=(boyut, boyut))
    Ellipse(pos=(hx, hy), size=(boyut, boyut))
    Triangle(
        points=[
            hx - boyut,
            hy + boyut * 0.35,
            hx + boyut,
            hy + boyut * 0.35,
            hx,
            hy - boyut * 0.95,
        ]
    )

  def _ciz_evler(self, cx, cy):
    b_olcek = 0.52 + (1.0 - self.bizim_ev_mesafe) * 0.85
    be_x = cx - 220
    be_w = 132 * b_olcek
    be_h = 100 * b_olcek
    Color(0.92, 0.84, 0.68, 1)
    Rectangle(pos=(be_x - be_w / 2, cy - be_h * 0.35), size=(be_w, be_h))
    Color(0.75, 0.22, 0.16, 1)
    Triangle(
        points=[
            be_x,
            cy + be_h * 0.95,
            be_x - be_w * 0.60,
            cy + be_h * 0.55,
            be_x + be_w * 0.60,
            cy + be_h * 0.55,
        ]
    )
    k_ev_olcek = 0.52 + (1.0 - self.komsunun_ev_mesafe) * 0.85
    ke_x = cx + 220
    ke_w = 136 * k_ev_olcek
    ke_h = 105 * k_ev_olcek
    Color(0.78, 0.86, 0.94, 1)
    Rectangle(pos=(ke_x - ke_w / 2, cy - ke_h * 0.35), size=(ke_w, ke_h))
    Color(0.88, 0.52, 0.14, 1)
    Triangle(
        points=[
            ke_x,
            cy + ke_h * 0.98,
            ke_x - ke_w * 0.62,
            cy + ke_h * 0.58,
            ke_x + ke_w * 0.62,
            cy + ke_h * 0.58,
        ]
    )
    if self.yan_benzinlik_gorunur:
      sx = cx + 330
      Color(0.88, 0.16, 0.14, 1)
      Rectangle(pos=(sx - 42, cy - 28), size=(84, 68))
      Color(1.0, 0.92, 0.25, 1)
      Rectangle(pos=(sx - 34, cy + 16), size=(68, 18))

  def _ciz_araba_ve_doritos(self, cx, cy):
    ax = cx + self.araba_x * 120
    ay = cy - 72 + math.sin(self.kalp_atisi * 2.5) * 3.5
    Color(0.05, 0.05, 0.07, 0.75)
    Ellipse(pos=(ax - 132, ay - 52), size=(264, 24))
    Color(0.78, 0.12, 0.14, 1)
    Rectangle(pos=(ax - 82, ay + 24), size=(162, 42))
    Color(1.0, 0.85, 0.35, 1)
    Rectangle(pos=(ax - 126, ay + 2), size=(252, 6))
    Color(0.92, 0.16, 0.16, 1)
    Rectangle(pos=(ax - 128, ay - 26), size=(256, 52))
    Color(0.55, 0.85, 0.98, 0.92)
    Rectangle(pos=(ax - 70, ay + 28), size=(64, 30))
    Rectangle(pos=(ax + 4, ay + 28), size=(64, 30))
    Color(1.0, 0.52, 0.0, 1)
    Triangle(points=[ax - 38, ay + 64, ax - 60, ay + 30, ax - 16, ay + 30])
    Color(1.0, 0.96, 0.65, 1)
    Rectangle(pos=(ax + 114, ay - 8), size=(14, 16))
    Color(1.0, 0.1, 0.1, 1)
    Rectangle(pos=(ax - 128, ay - 8), size=(12, 16))
    for tx in [ax - 78, ax + 62]:
      ty = ay - 30
      r = 26
      Color(0.08, 0.08, 0.10, 1)
      Ellipse(pos=(tx - r, ty - r), size=(r * 2, r * 2))
      Color(0.82, 0.85, 0.90, 1)
      Ellipse(pos=(tx - r * 0.55, ty - r * 0.55), size=(r * 1.1, r * 1.1))
      Color(0.15, 0.15, 0.18, 1)
      Line(
          points=[
              tx + math.cos(self.teker_aci) * (r * 0.5),
              ty + math.sin(self.teker_aci) * (r * 0.5),
              tx - math.cos(self.teker_aci) * (r * 0.5),
              ty - math.sin(self.teker_aci) * (r * 0.5),
          ],
          width=2.5,
      )

  def _ciz_siyah_beyaz_kedi(self, kx, ky, kw, kh):
    kuyruk_sal = math.sin(self.kalp_atisi * 4.5) * 16
    Color(0.08, 0.08, 0.10, 1)
    Ellipse(pos=(kx - kw * 0.50, ky - kh * 0.45), size=(kw * 0.96, kh * 0.78))
    Line(
        points=[
            kx + kw * 0.44,
            ky - kh * 0.12,
            kx + kw * 0.78,
            ky + kh * 0.30 + kuyruk_sal,
        ],
        width=5,
    )
    Color(0.97, 0.97, 0.98, 1)
    Ellipse(pos=(kx - kw * 0.46, ky - kh * 0.48), size=(kw * 0.52, kh * 0.68))
    Rectangle(pos=(kx - kw * 0.34, ky - kh * 0.82), size=(kw * 0.16, kh * 0.46))
    head_x = kx - kw * 0.24
    head_y = ky + kh * 0.26
    hr = kw * 0.30
    Color(0.08, 0.08, 0.10, 1)
    Ellipse(pos=(head_x - hr, head_y - hr * 0.88), size=(hr * 2, hr * 1.8))
    Triangle(
        points=[
            head_x - hr * 0.78,
            head_y + hr * 0.52,
            head_x - hr * 0.98,
            head_y + hr * 1.4,
            head_x - hr * 0.24,
            head_y + hr * 0.78,
        ]
    )
    Triangle(
        points=[
            head_x + hr * 0.15,
            head_y + hr * 0.78,
            head_x + hr * 0.78,
            head_y + hr * 1.4,
            head_x + hr * 0.78,
            head_y + hr * 0.52,
        ]
    )
    Color(0.32, 0.95, 0.45, 1)
    goz_r = max(6, hr * 0.28)
    Ellipse(pos=(head_x - hr * 0.56, head_y - hr * 0.04), size=(goz_r, goz_r))
    Ellipse(pos=(head_x - hr * 0.06, head_y - hr * 0.04), size=(goz_r, goz_r))
    if self.kedi_kalp_sure > 0:
      for i in range(3):
        self._ciz_kalp(
            kx - 35 + i * 35,
            ky + kh * 0.75 + math.sin(self.kalp_atisi * 4 + i) * 14,
            12,
        )

  def _ciz_mekan_sahnesi(self, cx, cy):
    if self.bolum == 15:
      Color(0.24, 0.36, 0.48, 1)
      Rectangle(pos=(0, cy), size=(self.width, self.height - cy))
      Color(0.45, 0.36, 0.28, 1)
      Rectangle(pos=(0, 0), size=(self.width, cy))
      Color(0.95, 0.78, 0.62, 1)
      Ellipse(pos=(cx - 22, cy + 72), size=(44, 44))
      Color(0.18, 0.52, 0.85, 1)
      Rectangle(pos=(cx - 30, cy + 12), size=(60, 62))
      Color(0.88, 0.52, 0.12, 1)
      Rectangle(pos=(cx - 110, cy - 30), size=(220, 65))
      Color(0.85, 0.25, 0.48, 1)
      Rectangle(pos=(cx - 75, cy + 28), size=(38, 28))
      Color(1.0, 0.65, 0.1, 1)
      Rectangle(pos=(cx + 35, cy + 28), size=(38, 28))
    elif self.bolum == 16:
      Color(0.18, 0.34, 0.26, 1)
      Rectangle(pos=(0, cy), size=(self.width, self.height - cy))
      Color(0.56, 0.42, 0.26, 1)
      Rectangle(pos=(0, 0), size=(self.width, cy))
      Color(0.10, 0.22, 0.15, 1)
      Rectangle(pos=(cx - 130, cy - 10), size=(260, 105))
    elif self.bolum == 17:
      Color(0.16, 0.28, 0.42, 1)
      Rectangle(pos=(0, cy), size=(self.width, self.height - cy))
      Color(0.48, 0.44, 0.38, 1)
      Rectangle(pos=(0, 0), size=(self.width, cy))
      Color(0.22, 0.65, 0.38, 1)
      Rectangle(pos=(cx - 95, cy - 25), size=(190, 95))
    elif self.bolum == 18:
      Color(0.24, 0.48, 0.72, 1)
      Rectangle(pos=(0, cy), size=(self.width, self.height - cy))
      Color(0.22, 0.24, 0.28, 1)
      Rectangle(pos=(0, 0), size=(self.width, cy))
      Color(0.85, 0.18, 0.16, 1)
      Rectangle(pos=(cx - 120, cy + 35), size=(240, 34))
      Color(0.90, 0.88, 0.82, 1)
      Rectangle(pos=(cx - 42, cy - 35), size=(84, 70))

  def ciz(self):
    w, h = self.width, self.height
    self.canvas.before.clear()
    with self.canvas.before:
      if not self.oyun_basladi:
        Color(0.18, 0.16, 0.22, 1)
        Rectangle(pos=(0, 0), size=(w, h))
        return

      bakis_ofset = -self.bakis_yonu * 175
      zipla_ofset = -self.ziplama_y * 0.42
      cx = w / 2 - self.oyuncu_x * 135 + bakis_ofset
      cy = h * 0.55 + math.sin(self.kol_sallanma) * 6 + zipla_ofset

      if self.bolum == 20:
        Color(0.10, 0.12, 0.18, 1)
        Rectangle(pos=(0, 0), size=(w, h))
        bar_w = w * 0.6
        bar_x = w * 0.2
        bar_y = h * 0.45
        Color(0.25, 0.28, 0.35, 1)
        Rectangle(pos=(bar_x, bar_y), size=(bar_w, 26))
        Color(0.92, 0.22, 0.22, 1)
        Rectangle(
            pos=(bar_x, bar_y),
            size=(bar_w * min(1.0, self.savas_yukleme / 100.0), 26),
        )
        return
      elif self.bolum == 19:
        Color(0.16, 0.22, 0.28, 1)
        Rectangle(pos=(0, 0), size=(w, h))
        Color(0.25, 0.42, 0.22, 1)
        Rectangle(pos=(0, 0), size=(w, cy))
        for i in range(self.savas_klon_sayisi):
          kx = w * 0.18 + (i % 2) * 38
          ky = h * 0.34 + (i // 2) * 38
          Color(0.92, 0.12, 0.12, 1)
          Rectangle(pos=(kx, ky), size=(28, 28))
        for i in range(self.savas_dusman_sayisi):
          dx = w * 0.72 + (i % 2) * 38
          dy = h * 0.34 + (i // 2) * 38
          if i % 2 == 0:
            Color(0.15, 0.45, 0.92, 1)
          else:
            Color(0.15, 0.72, 0.25, 1)
          Rectangle(pos=(dx, dy), size=(28, 28))
      elif self.arabada_mi or self.bolum == 12:
        Color(0.30, 0.65, 0.92, 1)
        Rectangle(pos=(0, cy), size=(w, h - cy))
        Color(0.20, 0.22, 0.26, 1)
        Rectangle(pos=(0, 0), size=(w, cy))
        serit_kayma = (self.araba_km % 120) if self.araba_km else 0
        Color(0.95, 0.82, 0.25, 0.85)
        for sx in range(-120, int(w) + 120, 120):
          Rectangle(pos=(sx - serit_kayma, cy * 0.45), size=(65, 8))
        self._ciz_evler(cx, cy)
        self._ciz_araba_ve_doritos(cx, cy)
      elif self.bolum in [15, 16, 17, 18]:
        self._ciz_mekan_sahnesi(cx, cy)
      elif self.bolum in [1, 3]:
        Color(0.32, 0.68, 0.95, 1)
        Rectangle(pos=(0, cy), size=(w, h - cy))
        Color(0.22, 0.58, 0.22, 1)
        Rectangle(pos=(0, 0), size=(w, cy))
        self._ciz_evler(cx, cy)
      elif self.bolum == 5:
        Color(0.24, 0.56, 0.82, 1)
        Rectangle(pos=(0, cy), size=(w, h - cy))
        Color(0.76, 0.68, 0.52, 1)
        Rectangle(pos=(0, 0), size=(w, cy))
        Color(0.92, 0.90, 0.84, 1)
        Rectangle(pos=(cx - 100, cy - 25), size=(200, 100))
      else:
        Color(0.28, 0.23, 0.18, 1)
        Rectangle(pos=(0, cy), size=(w, h - cy))
        Color(0.38, 0.26, 0.16, 1)
        Rectangle(pos=(0, 0), size=(w, cy))

      if not self.arabada_mi and self.bolum not in [4, 19, 20]:
        self._ciz_siyah_beyaz_kedi(cx + 150, cy - 55, 92, 68)

      if not self.arabada_mi and self.bolum not in [4, 19, 20]:
        olcek = 0.95 * (1.0 + self.doritos_hamle_efekt * 0.22)
        c_x = cx - 140
        c_y = (
            cy
            - 20
            + math.sin(self.kalp_atisi) * 9
            + self.doritos_hamle_efekt * 45
        )
        b = 120 * olcek
        Color(1.0, 0.52, 0.0, 1)
        Triangle(
            points=[
                c_x,
                c_y + b * 0.65,
                c_x - b * 0.6,
                c_y - b * 0.5,
                c_x + b * 0.6,
                c_y - b * 0.5,
            ]
        )

      # --- VERTİGO SARI TOP ---
      if self.vertigo_aktif:
        r = self.vertigo_r
        Color(1.0, 0.92, 0.05, 0.35)
        Ellipse(
            pos=(self.vertigo_x - r * 1.25, self.vertigo_y - r * 1.25),
            size=(r * 2.5, r * 2.5),
        )
        Color(1.0, 0.88, 0.0, 1)
        Ellipse(
            pos=(self.vertigo_x - r, self.vertigo_y - r), size=(r * 2, r * 2)
        )
        Color(1.0, 1.0, 0.65, 0.9)
        Ellipse(
            pos=(self.vertigo_x - r * 0.45, self.vertigo_y + r * 0.12),
            size=(r * 0.55, r * 0.45),
        )

      if self.altyazi_label.text:
        Color(0.04, 0.04, 0.06, 0.86)
        Rectangle(
            pos=(self.altyazi_label.x - 4, self.altyazi_label.y - 2),
            size=(self.altyazi_label.width + 8, self.altyazi_label.height + 4),
        )

      self._ciz_harita(w, h)

      if not self.arabada_mi:
        sal = math.sin(self.kol_sallanma) * (20 if self.havada_mi else 12)
        kol_y = (-20 + zipla_ofset * 0.7) + (18 if self.havada_mi else 0)
        Color(0.88, 0.72, 0.58, 1)
        Rectangle(pos=(w * 0.04, kol_y + sal), size=(88, 205))
        Rectangle(pos=(w * 0.96 - 88, kol_y - sal), size=(88, 205))

      Color(1, 1, 1, 0.25)
      Ellipse(
          pos=(
              self.joy_merkez_x - self.joy_dis_r,
              self.joy_merkez_y - self.joy_dis_r,
          ),
          size=(self.joy_dis_r * 2, self.joy_dis_r * 2),
      )
      Color(1, 0.65, 0.1, 0.8)
      Ellipse(
          pos=(self.joy_x - self.joy_ic_r, self.joy_y - self.joy_ic_r),
          size=(self.joy_ic_r * 2, self.joy_ic_r * 2),
      )


class OyunApp(App):

  def on_start(self):
    Window.bind(on_resize=self._ekran_degisti)
    if self.root:
      self.root._yerlesimi_guncelle()

  def _ekran_degisti(self, instance, width, height):
    if self.root:
      self.root._yerlesimi_guncelle()

  def build(self):
    try:
      from jnius import autoclass

      ActivityInfo = autoclass("android.content.pm.ActivityInfo")
      PythonActivity = autoclass("org.kivy.android.PythonActivity")
      activity = PythonActivity.mActivity
      if activity is not None:
        activity.setRequestedOrientation(
            ActivityInfo.SCREEN_ORIENTATION_LANDSCAPE
        )
    except Exception:
      pass
    return DoritosGTA5RPoyunu()


if __name__ == "__main__":
  OyunApp().run()
