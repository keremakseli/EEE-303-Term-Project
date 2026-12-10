# main.py
# Elektrik Yuk Tahmin Araci - arayuz (Tkinter).
# Solda 5 sayfa karti (Veri, Kesif, Tahmin, Rehber, Rapor), sagda secili sayfa, sag ustte dil secici.
# Calistirmak icin:  python main.py
#
# Dosyanin duzeni:
#   1) Renkler ve programin durumu
#   2) Arayuz parcalari (yazi, kart, buton, giris kutusu ...)
#   3) Sol menu, dil secici, sayfa gecisi
#   4) Veri   5) Kesif   6) Tahmin   7) Rehber   8) Rapor sayfalari
#   9) Arayuzu kuran ve programi baslatan fonksiyonlar

import base64                                # onizleme resmini Tkinter'a vermek icin
import io                                     # resmi diske yazmadan bellekte tutmak icin
import os                                    # dosya ve klasor yollari icin
import sys
import webbrowser                            # kaydedilen PDF'i bilgisayarin PDF okuyucusunda acmak icin                                   # hangi isletim sisteminde calistigimizi ogrenmek icin
import tkinter as tk                         # pencere, yazi, kutu gibi arayuz parcalari
from datetime import timedelta               # "1 saat sonra" gibi zaman hesaplari icin
from tkinter import filedialog, messagebox, ttk   # dosya secme penceresi, uyari kutulari, tablo

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg  # grafigi pencereye yerlestirmek icin

import data
import models
import plots
import rapor
import utils
from metinler import dil, metin              # dil: secili dil,  metin("anahtar"): o dildeki yazi

# ============================================================== 1) Renkler ve durum
SIYAH = "#000000"       # sol menu
ZEMIN = "#1C1C1E"       # sayfa arka plani
KART = "#2C2C2E"        # kartlar (plots.py'deki koyu temanin zemini ile ayni)
KOYU = "#3A3A3C"        # giris kutulari, secim cubuklari
ACIK = "#636366"        # secili secenek
YAN_KART = "#1C1C1E"    # sol menudeki kartlar
YAN_SECILI = "#3A3A3C"  # sol menude secili kart
CERCEVE = "#8E8E93"     # secili kartin ince kenarligi
BEYAZ = "#FFFFFF"
SOLUK = "#AEAEB2"       # ikincil yazilar
BASLIK = "#8E8E93"      # kart basliklari (KUCUK BUYUK HARF)

# Yazi tipleri: her isletim sisteminin kendi sik yazi tipi. FONT = normal yazi, INCE = buyuk rakamlar
if sys.platform == "darwin":                 # macOS
    FONT = "SF Pro"
    INCE = "HelveticaNeue-Thin"
elif sys.platform == "win32":                # Windows
    FONT = "Segoe UI"
    INCE = "Segoe UI Light"
else:                                        # Linux
    FONT = "DejaVu Sans"
    INCE = "DejaVu Sans"
KLASOR = os.path.dirname(os.path.abspath(__file__))  # bu dosyanin bulundugu klasor (ikon ve data burada)
TABLO_SINIRI = 1000          # tablo yavaslamasin diye en fazla bu kadar satir gosterilir
SAYFALAR = ["veri", "kesif", "tahmin", "rehber", "rapor"]
KESIF_GRAFIKLERI = ["profil", "sicaklik", "gunler", "yillik"]

# Programin durumu. Dil degisince arayuz bastan kurulur; bu bilgiler sayesinde hicbir sey kaybolmaz.
durum = {
    "veri": None,        # yuklu veri (kayit listesi); yoksa None
    "kaynak": None,      # verinin geldigi dosyanin adi; sentetik veride None
    "atlanan": 0,        # CSV'de atlanan bozuk satir sayisi
    "sayfa": "veri",     # su an acik olan sayfa
    "kesif": "profil",   # Kesif sayfasinda secili grafik
    "orman": False,      # rastgele orman acik mi
    "gun": "365",        # gun sayisi kutusundaki yazi
    "girdiler": None,    # son tahminin [tarih, saat, sicaklik] yazilari; tahmin yoksa None
    "son_tahmin": None,  # rapor icin son tahmin: {"hedef": kayit, "tahminler": {model: yuk}}
    "rapor_baslik": "",  # Rapor sayfasindaki kutularin yazilari (dil degisince kaybolmasin)
    "hazirlayan": "",
    "kime": "",
    "kucuk_ekran": False,  # ekran alcaksa (dizustu) buyuk yazilar biraz kuculur, her sey sigsin
    "dar_ekran": False,    # pencere darsa model kartlarindaki yazilar alt satira gecer
}
w = {}                   # sonradan degistirecegimiz arayuz parcalari (widget) burada tutulur


# ============================================================== 2) Arayuz parcalari
def yazi(ust, icerik="", boyut=13, renk=BEYAZ, kalin=False, font=FONT):
    """Bir yazi (Label) olusturur. Arka plani, icine kondugu kutunun rengini alir."""
    agirlik = "normal"
    if kalin:
        agirlik = "bold"
    return tk.Label(ust, text=icerik, fg=renk, bg=ust["bg"], font=(font, boyut, agirlik))


def kart(ust, renk=KART, boyut="yatay", yaricap=22, bosluk=18):
    """Koseleri yuvarlak kart. Tkinter'da yuvarlak kutu olmadigi icin bir Canvas'a (cizim alani)
    yuvarlak dikdortgen ciziyoruz, icerik icin ortasina bir Frame (kutu) koyuyoruz.
    Iki deger dondurur: (kartin kendisi, icerigin konacagi kutu).
    boyut: "yatay" -> genislik yerlesime, yukseklik icerige gore (cogu kart)
           "sar"   -> genislik ve yukseklik icerige gore (butonlar)
           "esnek" -> genislik ve yukseklik yerlesime gore (grafik kartlari)"""
    # Baslangicta genis aciyoruz ki icerik olculebilsin; icerik_degisti() sonra karti daraltir
    tuval = tk.Canvas(ust, bg=ust["bg"], highlightthickness=0, width=600, height=300)
    ic = tk.Frame(tuval, bg=renk)
    tuval.create_window(bosluk, bosluk, window=ic, anchor="nw", tags="ic")  # kutuyu tuvale yerlestir
    tuval.renk = renk                        # cizim icin gereken bilgileri kartin uzerine not et
    tuval.cizgi = ""                         # kenarlik rengi ("" = kenarlik yok)
    tuval.boyut = boyut
    tuval.yaricap = yaricap
    tuval.bosluk = bosluk
    tuval.ic = ic
    tuval.bind("<Configure>", kart_ciz)      # kartin boyu degisince yeniden ciz
    ic.bind("<Configure>", icerik_degisti)   # icerik buyuyunce/kuculunce karti uydur
    return tuval, ic


def kart_ciz(olay):
    """Kartin boyutu degistiginde yuvarlak dikdortgeni yeniden cizer."""
    tuval = olay.widget
    g = olay.width - 1                       # genislik
    y = olay.height - 1                      # yukseklik
    r = min(tuval.yaricap, y / 2)            # yaricap yuksekligin yarisini gecerse hap sekli olur
    # Koselerde ust uste 3 nokta var; smooth=True bu koseleri yumusatip yuvarlak yapar
    noktalar = [r, 0, g - r, 0, g, 0, g, r, g, y - r, g, y, g - r, y, r, y, 0, y, 0, y - r, 0, r, 0, 0]
    tuval.delete("arka")                     # eski cizimi sil
    tuval.create_polygon(noktalar, smooth=True, fill=tuval.renk, outline=tuval.cizgi, tags="arka")
    tuval.tag_lower("arka")                  # dikdortgen icerigin arkasinda kalsin
    if tuval.boyut != "sar":
        tuval.itemconfig("ic", width=olay.width - 2 * tuval.bosluk)    # icerik kart genisliginde
    if tuval.boyut == "esnek":
        tuval.itemconfig("ic", height=olay.height - 2 * tuval.bosluk)  # icerik kart yuksekliginde


def icerik_degisti(olay):
    """Kartin icerigi degisince kartin boyunu icerige uydurur."""
    tuval = olay.widget.master               # icerik kutusunun sahibi olan kart
    if tuval.boyut != "esnek":
        tuval.config(height=olay.widget.winfo_reqheight() + 2 * tuval.bosluk)  # reqheight: istenen yukseklik
    if tuval.boyut == "sar":
        tuval.config(width=olay.widget.winfo_reqwidth() + 2 * tuval.bosluk)


def renk_degistir(tuval, renk, cizgi=""):
    """Kartin rengini (ve icindeki her seyin arka planini) degistirir."""
    tuval.renk = renk
    tuval.cizgi = cizgi
    tuval.itemconfig("arka", fill=renk, outline=cizgi)
    arka_plan_ver(tuval.ic, renk)


def arka_plan_ver(kutu, renk):
    """Kutunun ve icindeki butun parcalarin arka planini boyar.
    Kutunun icinde baska kutular olabilecegi icin fonksiyon kendini tekrar cagirir."""
    kutu.config(bg=renk)
    for parca in kutu.winfo_children():      # winfo_children: kutunun icindeki parcalar
        arka_plan_ver(parca, renk)


def tikla(parca, fonksiyon, deger=None):
    """Parcaya ve icindeki her seye tiklaninca fonksiyon calissin.
    deger, fonksiyonun icinde 'olay.widget.deger' ile okunur (hangi karta tiklandi?)."""
    parca.bind("<Button-1>", fonksiyon)      # <Button-1> = farenin sol tusu
    parca.deger = deger
    parca.config(cursor="hand2")             # uzerine gelince el isareti
    for cocuk in parca.winfo_children():
        tikla(cocuk, fonksiyon, deger)


def buton(ust, icerik, fonksiyon, ana=False):
    """Hap seklinde buton. ana=True ise beyaz (sayfanin ana islemi), degilse koyu gri."""
    renk = KOYU
    yazi_rengi = BEYAZ
    if ana:
        renk = BEYAZ
        yazi_rengi = SIYAH
    tuval, ic = kart(ust, renk, "sar", yaricap=99, bosluk=6)
    yazi(ic, icerik, 13, yazi_rengi, kalin=True).pack(padx=12, pady=4)
    tikla(tuval, fonksiyon)
    return tuval


def giris(ust, varsayilan="", genislik=None):
    """Hap seklinde metin kutusu. Iki deger dondurur: (kart, kutu). Yazi kutu.get() ile okunur."""
    boyut = "yatay"                          # genislik verilmezse bulundugu yere yayilir
    if genislik is not None:
        boyut = "sar"
    tuval, ic = kart(ust, KOYU, boyut, yaricap=99, bosluk=6)
    kutu = tk.Entry(ic, font=(FONT, 14), fg=BEYAZ, bg=KOYU, insertbackground=BEYAZ,
                    relief="flat", bd=0, highlightthickness=0, width=genislik)  # insertbackground: imlec rengi
    kutu.pack(fill="x", padx=8, pady=3)
    kutu.insert(0, varsayilan)               # baslangic yazisi
    return tuval, kutu


def kart_basligi(ic, icerik):
    """Kartin sol ustundeki kucuk, buyuk harfli baslik."""
    etiket = yazi(ic, icerik.upper(), 11, BASLIK, kalin=True)
    etiket.pack(anchor="w")                  # anchor="w": sola yasla (w = west, bati)
    return etiket


def ust_bilgi(sayfa, baslik):
    """Sayfanin ustundeki ortali bolum: baslik, buyuk ince rakam ve iki satir aciklama.
    Sonradan degistirmek icin bu yazilari bir sozlukte dondurur."""
    alan = tk.Frame(sayfa, bg=ZEMIN)
    alan.pack(pady=(0, 10))
    parcalar = {}
    baslik_boyu = 26
    sayi_boyu = 56
    if durum["kucuk_ekran"]:                 # alcak ekranda yazilar biraz kuculur, her sey sigsin
        baslik_boyu = 22
        sayi_boyu = 38
    parcalar["baslik"] = yazi(alan, baslik, baslik_boyu)
    parcalar["sayi"] = yazi(alan, "—", sayi_boyu, font=INCE)
    parcalar["satir1"] = yazi(alan, "", 14, kalin=True)
    parcalar["satir2"] = yazi(alan, "", 14, SOLUK, kalin=True)
    for ad in ["baslik", "sayi", "satir1", "satir2"]:
        parcalar[ad].pack()                  # dordunu alt alta, ortali yerlestir
    return parcalar


def sayfa_basligi(sayfa, baslik, aciklama):
    """Buyuk rakami olmayan sayfalarin ustu: baslik ve bir aciklama. Aciklama yazisini dondurur."""
    alan = tk.Frame(sayfa, bg=ZEMIN)
    alan.pack(pady=(0, 18))
    if durum["kucuk_ekran"]:
        yazi(alan, baslik, 22).pack()
    else:
        yazi(alan, baslik, 26).pack()
    alt = yazi(alan, aciklama, 14, SOLUK, kalin=True)
    alt.config(wraplength=1050, justify="center")  # wraplength: bu genislikten uzunsa alt satira gec
    alt.pack(pady=(8, 0))
    return alt


def temizle(kutu):
    """Kutunun icindeki her seyi siler."""
    for parca in kutu.winfo_children():
        parca.destroy()


def grafik_goster(kutu, figur):
    """Matplotlib grafigini kutunun icine yerlestirir."""
    temizle(kutu)                            # eski grafigi kaldir
    tuval = FigureCanvasTkAgg(figur, master=kutu)
    tuval.draw()
    tuval.get_tk_widget().config(bg=KART, highlightthickness=0)
    tuval.get_tk_widget().pack(fill="both", expand=True)   # kutuyu tamamen doldur


def bos_mesaj(kutu, icerik):
    """Grafik yokken kutunun ortasina bilgi yazar."""
    temizle(kutu)
    etiket = yazi(kutu, icerik, 14, SOLUK)
    etiket.config(wraplength=500, justify="center")
    etiket.place(relx=0.5, rely=0.5, anchor="center")      # kutunun tam ortasi


def bildir(icerik):
    """Sol menunun altina kisa bir durum mesaji yazar."""
    w["bildirim"].config(text=icerik)


def mesgul(acik):
    """Uzun islemlerde fare imlecini bekleme imlecine cevirir."""
    if acik:
        w["pencere"].config(cursor="watch")
    else:
        w["pencere"].config(cursor="")
    w["pencere"].update()                    # degisiklik hemen ekrana yansisin


def kaynak_adi():
    """Verinin kaynagi: dosya adi ya da (secili dilde) 'Sentetik'."""
    if durum["kaynak"] is None:
        return metin("sentetik")
    return durum["kaynak"]


# ============================================================== 3) Sol menu, dil secici, sayfa gecisi
def menu_karti(menu, anahtar, sayi, alt_sol, alt_sag):
    """Sol menuye bir sayfa karti ekler: sol ustte isim, sag ustte buyuk rakam, altta iki bilgi."""
    bosluk = 16
    isim_boyu = 19
    sayi_boyu = 25
    if durum["kucuk_ekran"]:                 # alcak ekranda 5 kart sigsin diye kartlar incelir
        bosluk = 8
        isim_boyu = 16
        sayi_boyu = 21
    tuval, ic = kart(menu, YAN_KART, yaricap=18, bosluk=bosluk)
    tuval.pack(fill="x", padx=14, pady=4)
    ust = tk.Frame(ic, bg=YAN_KART)          # ust satir
    ust.pack(fill="x")
    sol = tk.Frame(ust, bg=YAN_KART)         # ust satirin solu: isim ve aciklama alt alta
    sol.pack(side="left", anchor="n")
    yazi(sol, metin("sayfa_" + anahtar), isim_boyu, kalin=True).pack(anchor="w")
    yazi(sol, metin("sayfa_" + anahtar + "_alt"), 12, SOLUK, kalin=True).pack(anchor="w")
    sayi_yazisi = yazi(ust, sayi, sayi_boyu, font=INCE)
    sayi_yazisi.pack(side="right", anchor="n")
    alt = tk.Frame(ic, bg=YAN_KART)          # alt satir
    alt.pack(fill="x", pady=(bosluk, 0))
    sol_yazi = yazi(alt, alt_sol, 13, kalin=True)
    sol_yazi.pack(side="left")
    yazi(alt, alt_sag, 13, SOLUK, kalin=True).pack(side="right")
    tikla(tuval, menu_tiklandi, anahtar)     # karta tiklaninca o sayfa acilsin
    w["menu_" + anahtar] = tuval             # sonradan degistirecegimiz parcalari sakla
    w["menu_" + anahtar + "_sayi"] = sayi_yazisi
    w["menu_" + anahtar + "_alt"] = sol_yazi


def sol_menu_kur(menu):
    # Ust kisim: logo (siyah kare icinde beyaz Y) + uygulama adi
    ust = tk.Frame(menu, bg=SIYAH)
    ust.pack(fill="x", padx=18, pady=(18, 12))
    logo, logo_ic = kart(ust, SIYAH, "sar", yaricap=12, bosluk=4)
    logo.cizgi = KOYU                        # siyah zeminde kaybolmasin diye ince gri kenarlik
    yazi(logo_ic, "Y", 22, kalin=True).pack(padx=8, pady=1)
    logo.pack(side="left", padx=(0, 12))
    isim = tk.Frame(ust, bg=SIYAH)
    isim.pack(side="left")
    yazi(isim, metin("uygulama_adi"), 19, kalin=True).pack(anchor="w")
    yazi(isim, metin("uygulama_alt"), 11, SOLUK).pack(anchor="w")
    menu_karti(menu, "veri", "—", metin("yuklenmedi"), metin("birim_kayit"))
    menu_karti(menu, "kesif", "4", metin("kesif_" + durum["kesif"]), metin("birim_grafik"))
    menu_karti(menu, "tahmin", "—", metin("henuz_yok"), "MW")
    menu_karti(menu, "rehber", "?", metin("rehber_alt_sol"), "")
    menu_karti(menu, "rapor", "—", metin("rapor_bekliyor"), metin("birim_sayfa"))
    w["bildirim"] = yazi(menu, metin("baslangic_mesaji"), 12, SOLUK)
    w["bildirim"].config(wraplength=230, justify="left")
    w["bildirim"].pack(side="bottom", anchor="w", padx=22, pady=14)   # menunun en altina


def dil_secici_kur(ust):
    """Sag ustteki TR / EN secici. Secili dil acik renkte gorunur."""
    kutu = tk.Frame(ust, bg=ZEMIN)           # seciciyi bir kutuya koyuyoruz ki sayfalarin onune alinabilsin
    secici, ic = kart(kutu, KOYU, "sar", yaricap=99, bosluk=4)
    secici.pack()
    for kod in ["tr", "en"]:
        secenek, secenek_ic = kart(ic, KOYU, "sar", yaricap=99, bosluk=4)
        secenek.pack(side="left")
        yazi(secenek_ic, kod.upper(), 12, kalin=True).pack(padx=8, pady=1)
        if kod == dil["secili"]:
            renk_degistir(secenek, ACIK)
        tikla(secenek, dil_tiklandi, kod)
    kutu.place(relx=1.0, x=-24, y=18, anchor="ne")     # sag ust kose (ne = north-east, kuzeydogu)
    w["dil_kutusu"] = kutu


def dil_tiklandi(olay):
    """Dil degisince yazilari ve girdileri saklayip butun arayuzu yeni dilde yeniden kurar."""
    if olay.widget.deger == dil["secili"]:
        return                               # zaten secili dile tiklandi
    durum["gun"] = w["gun"].get()            # kutulardaki yazilari kaybetme (dil degismeden once)
    rapor_kutularini_sakla()
    dil["secili"] = olay.widget.deger
    arayuzu_kur()


def menu_tiklandi(olay):
    sayfayi_goster(olay.widget.deger)


def sayfayi_goster(anahtar):
    """Secilen sayfayi one getirir ve sol menude o karti vurgular."""
    durum["sayfa"] = anahtar
    w["sayfa_" + anahtar].tkraise()          # tkraise: ust uste duran sayfalardan bunu en one al
    for sayfa in SAYFALAR:
        if sayfa == anahtar:
            renk_degistir(w["menu_" + sayfa], YAN_SECILI, CERCEVE)
        else:
            renk_degistir(w["menu_" + sayfa], YAN_KART)
    w["dil_kutusu"].lift()                   # dil secici sayfanin ustunde (onunde) kalsin
    if anahtar == "rapor":
        rapor_onizle()                       # rapor sayfasi acilinca onizlemeyi guncelle


# ============================================================== 4) Veri sayfasi
def veri_sayfasi_kur(sayfa):
    w["veri_ust"] = ust_bilgi(sayfa, metin("sayfa_veri"))
    w["veri_ust"]["satir1"].config(text=metin("veri_yok"))
    w["veri_ust"]["satir2"].config(text=metin("veri_yok_ipucu"))

    # Islem satiri: gun sayisi, uret, CSV yukle, disa aktar
    satir = tk.Frame(sayfa, bg=ZEMIN)
    satir.pack(pady=(0, 20))
    yazi(satir, metin("gun_araligi"), 13, SOLUK, kalin=True).pack(side="left", padx=(0, 8))
    kutu, w["gun"] = giris(satir, durum["gun"], genislik=4)
    kutu.pack(side="left", padx=(0, 10))
    w["gun"].bind("<Return>", sentetik_uret)  # Enter tusu da veri uretsin
    buton(satir, metin("sentetik_uret"), sentetik_uret, ana=True).pack(side="left", padx=(0, 10))
    buton(satir, metin("csv_yukle"), csv_yukle).pack(side="left", padx=(0, 10))
    buton(satir, metin("disa_aktar"), disa_aktar).pack(side="left")

    # Uc ozet karti yan yana (grid = izgara yerlesimi: satir ve sutun numarasiyla)
    ozet = tk.Frame(sayfa, bg=ZEMIN)
    ozet.pack(fill="x", pady=(0, 14))
    sutun = 0
    for anahtar in ["kayit", "donem", "sicaklik"]:
        tuval, ic = kart(ozet)
        tuval.grid(row=0, column=sutun, sticky="ew", padx=7)        # sticky="ew": sutunu yatayda doldur
        ozet.columnconfigure(sutun, weight=1, uniform="ozet")       # uc sutun esit genislikte
        kart_basligi(ic, metin("ozet_" + anahtar))
        w["ozet_" + anahtar] = yazi(ic, "—", 28)
        w["ozet_" + anahtar].pack(anchor="w", pady=(6, 2))
        w["ozet_" + anahtar + "_alt"] = yazi(ic, " ", 13, SOLUK, kalin=True)
        w["ozet_" + anahtar + "_alt"].pack(anchor="w")
        sutun = sutun + 1

    # Kayitlar tablosu
    tuval, ic = kart(sayfa, boyut="esnek")
    tuval.pack(fill="both", expand=True, padx=7)                     # kalan butun alani kapla
    bas = tk.Frame(ic, bg=KART)
    bas.pack(fill="x", pady=(0, 8))
    yazi(bas, metin("kayitlar").upper(), 11, BASLIK, kalin=True).pack(side="left")
    w["tablo_bilgi"] = yazi(bas, "", 12, SOLUK, kalin=True)
    w["tablo_bilgi"].pack(side="right")
    sutunlar = ["tarih", "saat", "gun", "sicaklik", "yuk"]
    w["tablo"] = ttk.Treeview(ic, columns=sutunlar, show="headings")  # show="headings": sadece sutun basliklari
    for sutun_adi in sutunlar:
        w["tablo"].heading(sutun_adi, text=metin("sutun_" + sutun_adi), anchor="w")
        w["tablo"].column(sutun_adi, width=120, anchor="w")
    w["tablo"].tag_configure("cift", background="#323234")          # her ikinci satir biraz farkli tonda
    w["kaydirma"] = ttk.Scrollbar(ic, orient="vertical", command=w["tablo"].yview)
    w["tablo"].configure(yscrollcommand=w["kaydirma"].set)           # tablo ile kaydirma cubugunu bagla
    w["tablo"].pack(side="left", fill="both", expand=True)           # kaydirma cubugu veri gelince eklenir


def sentetik_uret(olay=None):
    hata = utils.tam_sayi_kontrol(w["gun"].get(), 35, 730, metin("alan_gun"))
    if hata != "":
        messagebox.showerror(metin("hatali_giris"), hata)
        return
    mesgul(True)
    veri = data.sentetik_uret(int(utils.sayiya_cevir(w["gun"].get())))
    mesgul(False)
    veri_yukle(veri, None, 0)                # None: kaynak dosya yok, sentetik


def csv_yukle(olay=None):
    yol = filedialog.askopenfilename(title=metin("csv_sec"), initialdir=os.path.join(KLASOR, "data"),
                                     filetypes=[("CSV", "*.csv")])
    if yol == "":
        return                               # kullanici vazgecti
    veri, atlanan, hata = data.csv_oku(yol)
    if hata != "":
        messagebox.showerror(metin("csv_okunamadi"), hata)
        return
    if len(veri) < 48:                       # tahmin icin en az 2 gunluk veri gerekir
        messagebox.showerror(metin("veri_yetersiz"), metin("veri_yetersiz_aciklama").format(adet=len(veri)))
        return
    veri_yukle(veri, os.path.basename(yol), atlanan)   # basename: yoldan sadece dosya adi
    if atlanan > 0:
        messagebox.showinfo(metin("bozuk_satirlar"), metin("bozuk_satirlar_aciklama").format(adet=atlanan))


def disa_aktar(olay=None):
    if durum["veri"] is None:
        messagebox.showwarning(metin("veri_yok"), metin("once_veri"))
        return
    yol = filedialog.asksaveasfilename(defaultextension=".csv", initialfile="yuk_verisi.csv",
                                       initialdir=os.path.expanduser("~"),   # kullanicinin ana klasoru
                                       filetypes=[("CSV", "*.csv")])
    if yol == "":
        return
    data.csv_kaydet(durum["veri"], yol)
    bildir(metin("kaydedildi") + " " + os.path.basename(yol))


def veri_yukle(veri, kaynak, atlanan):
    """Yeni veriyi kaydeder ve butun sayfalari gunceller."""
    durum["veri"] = veri
    durum["kaynak"] = kaynak
    durum["atlanan"] = atlanan
    durum["girdiler"] = None                 # eski tahmin yeni veriye ait degil
    durum["son_tahmin"] = None
    veriyi_goster()
    tahmin_sifirla()
    bildir(metin("veri_yuklendi"))


def veriyi_goster():
    """Yuklu veriyi ust bilgiye, ozet kartlarina, tabloya ve sol menuye yazar."""
    veri = durum["veri"]
    ozet = data.veri_ozeti(veri)

    w["veri_ust"]["sayi"].config(text=utils.binlik(ozet["yuk_ort"]))
    w["veri_ust"]["satir1"].config(text=metin("ortalama_yuk"))
    w["veri_ust"]["satir2"].config(text=metin("en_yuksek_dusuk").format(
        en_yuksek=utils.binlik(ozet["yuk_max"]), en_dusuk=utils.binlik(ozet["yuk_min"])))

    w["ozet_kayit"].config(text=utils.binlik(ozet["kayit"]) + " " + metin("birim_saat"))
    w["ozet_kayit_alt"].config(text=metin("kayit_alt").format(gun=ozet["kayit"] // 24, eksik=ozet["eksik_saat"]))
    w["ozet_donem"].config(text=ozet["baslangic"].strftime("%d.%m.%Y"))
    w["ozet_donem_alt"].config(text="→ " + utils.tarih_yaz(ozet["bitis"]))
    w["ozet_sicaklik"].config(text=utils.ondalik(ozet["sic_min"]) + "° / " + utils.ondalik(ozet["sic_max"]) + "°")
    w["ozet_sicaklik_alt"].config(text=metin("sicaklik_alt").format(kaynak=kaynak_adi(), adet=durum["atlanan"]))

    for satir in w["tablo"].get_children():  # tablodaki eski satirlari sil
        w["tablo"].delete(satir)
    sira = 0
    for kayit in veri[:TABLO_SINIRI]:        # en fazla ilk TABLO_SINIRI kayit
        etiket = ""
        if sira % 2 == 1:                    # tek numarali satirlar biraz farkli renkte
            etiket = "cift"
        w["tablo"].insert("", "end", tags=(etiket,), values=(
            kayit["tarih"].strftime("%d.%m.%Y"), kayit["tarih"].strftime("%H:%M"),
            metin("gunler")[kayit["gun"]], utils.ondalik(kayit["sicaklik"]), utils.binlik(kayit["yuk"])))
        sira = sira + 1
    w["kaydirma"].pack(side="right", fill="y")   # tablo artik dolu: kaydirma cubugunu goster
    w["tablo_bilgi"].config(text=metin("tablo_bilgi").format(gosterilen=min(len(veri), TABLO_SINIRI), toplam=len(veri)))

    w["menu_veri_sayi"].config(text=utils.binlik(len(veri)))
    kisa_ad = kaynak_adi()
    if len(kisa_ad) > 18:
        kisa_ad = kisa_ad[:16] + "…"         # uzun dosya adi menu kartindan tasmasin
    w["menu_veri_alt"].config(text=kisa_ad)
    w["menu_rapor_sayi"].config(text="3")    # rapor 3 sayfa
    w["menu_rapor_alt"].config(text=metin("rapor_hazir"))
    kesif_ciz()


# ============================================================== 5) Kesif sayfasi
def kesif_sayfasi_kur(sayfa):
    w["kesif_aciklama"] = sayfa_basligi(sayfa, metin("sayfa_kesif"), "")

    # Secim cubugu: koyu bir hap icinde dort secenek; secili olan acik renkli
    cubuk, cubuk_ic = kart(sayfa, KOYU, "sar", yaricap=99, bosluk=4)
    cubuk.pack(pady=(0, 18))
    for anahtar in KESIF_GRAFIKLERI:
        tuval, ic = kart(cubuk_ic, KOYU, "sar", yaricap=99, bosluk=5)
        tuval.pack(side="left")
        yazi(ic, metin("kesif_" + anahtar), 13, kalin=True).pack(padx=10, pady=2)
        tikla(tuval, secenek_tiklandi, anahtar)
        w["secenek_" + anahtar] = tuval

    tuval, w["kesif_alan"] = kart(sayfa, boyut="esnek")
    tuval.pack(fill="both", expand=True, padx=7)
    bos_mesaj(w["kesif_alan"], metin("kesif_bos"))
    kesif_ciz()


def secenek_tiklandi(olay):
    durum["kesif"] = olay.widget.deger
    kesif_ciz()


def kesif_ciz():
    """Secili grafigi cizer, secim cubugunu ve aciklamayi gunceller."""
    secili = durum["kesif"]
    for anahtar in KESIF_GRAFIKLERI:
        if anahtar == secili:
            renk_degistir(w["secenek_" + anahtar], ACIK)
        else:
            renk_degistir(w["secenek_" + anahtar], KOYU)
    w["menu_kesif_alt"].config(text=metin("kesif_" + secili))
    if durum["veri"] is None:
        w["kesif_aciklama"].config(text=metin("kesif_bos_aciklama"))
        return                               # veri yoksa cizecek bir sey yok
    w["kesif_aciklama"].config(text=plots.aciklama(secili, durum["veri"]))  # veriden hesaplanan aciklama
    figur, eksen = plots.yeni_grafik()       # bos grafik ve cizim alani
    if secili == "profil":
        plots.gunluk_profil(eksen, durum["veri"])
    elif secili == "sicaklik":
        plots.sicaklik_yuk(eksen, durum["veri"])
    elif secili == "gunler":
        plots.gun_bazinda(eksen, durum["veri"])
    else:
        plots.yillik_seyir(eksen, durum["veri"])
    grafik_goster(w["kesif_alan"], figur)


# ============================================================== 6) Tahmin sayfasi
def tahmin_sayfasi_kur(sayfa):
    w["tahmin_ust"] = ust_bilgi(sayfa, metin("sayfa_tahmin"))
    govde = tk.Frame(sayfa, bg=ZEMIN)
    govde.pack(fill="both", expand=True)

    # Sol: girdi formu (sabit genislik)
    form, ic = kart(govde, boyut="esnek", bosluk=18)
    form.config(width=285)
    form.pack(side="left", fill="y", padx=7)
    kart_basligi(ic, metin("girdiler"))
    # Izin verilen aralik: "Ilk" ve "Son" alt alta, tarihler ayni hizada (grid = satir/sutun yerlesimi)
    aralik = tk.Frame(ic, bg=KART)
    aralik.pack(anchor="w", pady=(10, 2))
    yazi(aralik, metin("ilk_saat"), 12, SOLUK, kalin=True).grid(row=0, column=0, sticky="w", padx=(0, 10))
    yazi(aralik, metin("son_saat"), 12, SOLUK, kalin=True).grid(row=1, column=0, sticky="w", padx=(0, 10))
    w["aralik_ilk"] = yazi(aralik, "—", 12, kalin=True)
    w["aralik_ilk"].grid(row=0, column=1, sticky="w")
    w["aralik_son"] = yazi(aralik, "—", 12, kalin=True)
    w["aralik_son"].grid(row=1, column=1, sticky="w")
    w["hata"] = yazi(ic, "", 13, BEYAZ, kalin=True)          # hata mesajlari burada gorunur
    w["hata"].config(wraplength=230, justify="left")
    w["hata"].pack(anchor="w")

    giris_alani(ic, "tarih", metin("alan_tarih_ornek"), "", tahmin_et)   # Enter: tahmin yap
    giris_alani(ic, "saat", metin("alan_saat_ornek"), "18", tahmin_et)
    giris_alani(ic, "sicaklik", metin("alan_sicaklik_ornek"), "20", tahmin_et)

    w["orman_dugme"], dugme_ic = kart(ic, KOYU, "sar", yaricap=99, bosluk=6)
    w["orman_yazi"] = yazi(dugme_ic, "", 13, kalin=True)
    w["orman_yazi"].pack(padx=10, pady=3)
    w["orman_dugme"].pack(anchor="w", pady=8)
    if models.SKLEARN_VAR:
        tikla(w["orman_dugme"], orman_degistir)
        orman_dugmesini_boya()
    else:
        w["orman_yazi"].config(text=metin("orman_yok"), fg=SOLUK)
    buton(ic, metin("tahmin_et"), tahmin_et, ana=True).pack(anchor="w")

    # Sag: model kartlari ve grafik
    sag = tk.Frame(govde, bg=ZEMIN)
    sag.pack(side="left", fill="both", expand=True)
    w["sonuclar"] = tk.Frame(sag, bg=ZEMIN)
    w["sonuclar"].pack(fill="x")
    tuval, w["tahmin_alan"] = kart(sag, boyut="esnek")
    tuval.pack(fill="both", expand=True, padx=7)
    tahmin_bos()


def giris_alani(ic, anahtar, etiket, varsayilan, enter_fonksiyonu):
    """Formda bir baslik ve altinda bir giris kutusu olusturur; kutuyu w[anahtar]'a kaydeder.
    Kutudayken Enter'a basilinca enter_fonksiyonu calisir."""
    bosluk = 8
    if durum["kucuk_ekran"]:
        bosluk = 4                           # alcak ekranda kutular birbirine biraz daha yakin
    yazi(ic, etiket, 12, SOLUK, kalin=True).pack(anchor="w", pady=(bosluk, 3))
    tuval, w[anahtar] = giris(ic, varsayilan)
    tuval.pack(fill="x")
    w[anahtar].bind("<Return>", enter_fonksiyonu)


def tahmin_bos():
    """Tahmin sayfasini 'henuz tahmin yok' haline getirir."""
    w["tahmin_ust"]["sayi"].config(text="—")
    w["tahmin_ust"]["satir1"].config(text=metin("henuz_tahmin_yok"))
    w["tahmin_ust"]["satir2"].config(text=metin("tahmin_ipucu"))
    temizle(w["sonuclar"])
    bos_mesaj(w["tahmin_alan"], metin("tahmin_bos"))


def orman_degistir(olay=None):
    """Rastgele orman dugmesine her basista acik/kapali arasinda gecer."""
    durum["orman"] = not durum["orman"]      # not: True ise False, False ise True yapar
    orman_dugmesini_boya()


def orman_dugmesini_boya():
    if durum["orman"]:
        w["orman_yazi"].config(text="●  " + metin("orman_acik"))
        renk_degistir(w["orman_dugme"], ACIK)
    else:
        w["orman_yazi"].config(text="○  " + metin("orman_kapali"))
        renk_degistir(w["orman_dugme"], KOYU)


def ilk_saat():
    """Tahmin yapilabilecek ilk saat: verinin son kaydindan 1 saat sonrasi."""
    return durum["veri"][-1]["tarih"] + timedelta(hours=1)


def son_saat():
    """Tahmin yapilabilecek son saat: verinin son kaydindan 24 saat sonrasi."""
    return durum["veri"][-1]["tarih"] + timedelta(hours=24)


def hata_goster(mesaj):
    """Formdaki hata yazisini gosterir; mesaj "" ise hata yazisini siler."""
    if mesaj == "":
        w["hata"].config(text="")
    else:
        w["hata"].config(text="⚠  " + mesaj)


def tahmin_sifirla():
    """Yeni veri gelince formu varsayilan degerlerle doldurur, eski sonuclari siler."""
    varsayilan = ilk_saat().replace(hour=18)    # aksam 18:00 izin verilen araliktaysa onu sec
    if varsayilan < ilk_saat() or varsayilan > son_saat():
        varsayilan = ilk_saat()                  # degilse ilk izin verilen saati sec
    w["aralik_ilk"].config(text=utils.tarih_yaz(ilk_saat()))
    w["aralik_son"].config(text=utils.tarih_yaz(son_saat()))
    kutuya_yaz(w["tarih"], varsayilan.strftime("%d.%m.%Y"))
    kutuya_yaz(w["saat"], str(varsayilan.hour))
    kutuya_yaz(w["sicaklik"], str(durum["veri"][-1]["sicaklik"]))  # son bilinen sicaklik
    hata_goster("")
    w["menu_tahmin_sayi"].config(text="—")
    w["menu_tahmin_alt"].config(text=metin("henuz_yok"))
    tahmin_bos()


def kutuya_yaz(kutu, icerik):
    """Giris kutusundaki yaziyi siler ve yerine yenisini yazar."""
    kutu.delete(0, "end")                    # 0'dan sona kadar sil
    kutu.insert(0, icerik)


def tahmin_et(olay=None):
    """Girdileri kontrol eder, modelleri calistirir, sonuc kartlarini ve grafigi cizer."""
    if durum["veri"] is None:
        hata_goster(metin("once_veri"))
        return

    # 1) Girdileri kontrol et; sorun varsa formda goster ve dur
    tarih_yazisi = w["tarih"].get()
    saat_yazisi = w["saat"].get()
    sicaklik_yazisi = w["sicaklik"].get()
    tarih = utils.tarih_coz(tarih_yazisi)
    if tarih is None:
        hata_goster(metin("hata_tarih"))
        return
    hata = utils.tam_sayi_kontrol(saat_yazisi, 0, 23, metin("alan_saat"))
    if hata != "":
        hata_goster(hata)
        return
    hata = utils.sayi_kontrol(sicaklik_yazisi, -40, 55, metin("alan_sicaklik"))
    if hata != "":
        hata_goster(hata)
        return
    hedef_tarih = tarih + timedelta(hours=int(utils.sayiya_cevir(saat_yazisi)))  # gun + saat
    if hedef_tarih < ilk_saat() or hedef_tarih > son_saat():
        hata_goster(metin("hata_aralik_disi"))
        return
    sicaklik = utils.sayiya_cevir(sicaklik_yazisi)
    hedef = data.kayit_olustur(hedef_tarih, sicaklik, None)   # yuku bilinmeyen kayit

    # 2) Modelleri egit (gerekiyorsa)
    mesgul(True)
    hata = models.hazirla(durum["veri"], durum["orman"])
    mesgul(False)
    if hata != "":
        hata_goster(hata)
        return
    hata_goster("")
    durum["girdiler"] = [tarih_yazisi, saat_yazisi, sicaklik_yazisi]  # dil degisirse tekrar kullanmak icin

    # 3) Her modeli calistir ve bir kart ciz
    temizle(w["sonuclar"])
    for sutun in range(4):                   # onceki tahminin sutun ayarlarini sifirla
        w["sonuclar"].columnconfigure(sutun, weight=0, uniform="")
    dunku = models.onceki_yuk(hedef, 24)
    tahminler = {}                           # model adi -> tahmin
    sutun = 0
    for model_adi in models.model_listesi(durum["orman"]):
        deger = models.tahmin(model_adi, hedef)
        if deger is None:
            continue                         # bu model bu saat icin hesaplayamadi, atla
        tahminler[model_adi] = deger
        model_karti(sutun, model_adi, deger, dunku)
        sutun = sutun + 1

    if len(tahminler) == 0:                  # hicbir model bu saat icin hesaplayamadi (veride bosluk var)
        hata_goster(metin("hata_model_yok"))
        tahmin_bos()
        return

    # 4) Ustteki buyuk rakam: modellerin ortalamasi
    toplam = 0
    for model_adi in tahminler:
        toplam = toplam + tahminler[model_adi]
    ortalama = toplam / len(tahminler)
    gun_adi = metin("gunler")[hedef["gun"]]
    w["tahmin_ust"]["sayi"].config(text=utils.binlik(ortalama))
    w["tahmin_ust"]["satir1"].config(text=metin("model_ortalamasi"))
    w["tahmin_ust"]["satir2"].config(text=utils.tarih_yaz(hedef_tarih) + " " + gun_adi + " · "
                                     + utils.ondalik(sicaklik) + " °C")
    w["menu_tahmin_sayi"].config(text=utils.binlik(ortalama))
    w["menu_tahmin_alt"].config(text=hedef_tarih.strftime("%d.%m %H:00"))

    figur, eksen = plots.yeni_grafik()
    plots.tahmin_grafigi(eksen, durum["veri"], hedef, tahminler)
    grafik_goster(w["tahmin_alan"], figur)
    durum["son_tahmin"] = {"hedef": hedef, "tahminler": tahminler}   # Rapor sayfasi kullanacak


def model_karti(sutun, model_adi, deger, dunku):
    """Bir modelin sonucunu gosteren kucuk kart: isim, tahmin ve dune gore degisim."""
    tuval, ic = kart(w["sonuclar"], bosluk=12)
    tuval.grid(row=0, column=sutun, sticky="nsew", padx=7, pady=(0, 14))   # nsew: kartlar esit yukseklikte
    w["sonuclar"].columnconfigure(sutun, weight=1, uniform="sonuc")       # kartlar esit genislikte
    satir_boyu = 300                         # genis ekranda yazilar tek satir
    if durum["dar_ekran"]:
        satir_boyu = 95                      # dar ekranda sigmazsa alt satira gecsin
    bas = tk.Frame(ic, bg=KART)
    bas.pack(anchor="w")
    yazi(bas, plots.MODEL_SEMBOL[model_adi], 10, plots.R[model_adi]).pack(side="left", padx=(0, 5))
    isim = yazi(bas, metin("model_" + model_adi).upper(), 10, BASLIK, kalin=True)
    isim.config(wraplength=satir_boyu, justify="left")
    isim.pack(side="left")
    yazi(ic, utils.binlik(deger), 26, font=INCE).pack(anchor="w", pady=(4, 0))
    if dunku is None:
        degisim = metin("dun_yok")
    else:
        fark = (deger - dunku) / dunku * 100   # dune gore yuzde degisim
        if fark >= 0:
            degisim = "▲ " + metin("dune_gore").format(yuzde=utils.ondalik(fark))
        else:
            degisim = "▼ " + metin("dune_gore").format(yuzde=utils.ondalik(-fark))
    alt = yazi(ic, degisim, 11, SOLUK, kalin=True)
    alt.config(wraplength=satir_boyu + 20, justify="left")
    alt.pack(anchor="w")


# ============================================================== 7) Rehber sayfasi
def rehber_sayfasi_kur(sayfa):
    sayfa_basligi(sayfa, metin("sayfa_rehber"), metin("rehber_aciklama"))
    izgara = tk.Frame(sayfa, bg=ZEMIN)
    izgara.pack(fill="both", expand=True)
    izgara.columnconfigure(0, weight=1, uniform="rehber")   # iki esit sutun
    izgara.columnconfigure(1, weight=1, uniform="rehber")
    sira = 0
    for konu in ["veri", "kesif", "tahmin", "rapor", "modeller", "csv"]:
        tuval, ic = kart(izgara)
        tuval.grid(row=sira // 2, column=sira % 2, sticky="nsew", padx=7, pady=7)  # // tam bolme, % kalan
        kart_basligi(ic, metin("rehber_" + konu + "_baslik"))
        govde = yazi(ic, metin("rehber_" + konu), 14)
        govde.config(justify="left")         # her madde ayri satirda, hepsi ayni hizadan baslasin
        govde.pack(anchor="w", pady=(10, 0))
        if konu == "csv":                    # CSV kartina ornek dosya icerigini es aralikli yazi tipiyle ekle
            ornek = yazi(ic, "tarih,sicaklik,yuk\n2024-01-01 00:00,1.5,31428.5", 13, SOLUK, font="Menlo")
            ornek.config(justify="left")     # satirlari sola yasla
            ornek.pack(anchor="w", pady=(8, 0))
        sira = sira + 1


# ============================================================== 8) Rapor (PDF) sayfasi
def rapor_sayfasi_kur(sayfa):
    sayfa_basligi(sayfa, metin("sayfa_rapor"), metin("rapor_aciklama"))
    govde = tk.Frame(sayfa, bg=ZEMIN)
    govde.pack(fill="both", expand=True)

    # Sol: rapor bilgileri, icerik listesi ve butonlar
    form, ic = kart(govde, boyut="esnek", bosluk=18)
    form.config(width=300)
    form.pack(side="left", fill="y", padx=7)
    kart_basligi(ic, metin("rapor_bilgileri"))
    baslik = durum["rapor_baslik"]
    if baslik == "":
        baslik = metin("rapor_varsayilan_baslik")   # ilk acilista hazir bir baslik olsun
    giris_alani(ic, "rapor_baslik", metin("alan_rapor_baslik"), baslik, rapor_onizle)  # Enter: onizle
    giris_alani(ic, "hazirlayan", metin("alan_hazirlayan"), durum["hazirlayan"], rapor_onizle)
    giris_alani(ic, "kime", metin("alan_kime"), durum["kime"], rapor_onizle)

    bosluk = tk.Frame(ic, bg=KART, height=16)  # bos satir
    bosluk.pack()
    kart_basligi(ic, metin("rapor_icerik"))
    for anahtar in ["icerik_1", "icerik_2", "icerik_3"]:
        satir = yazi(ic, metin(anahtar), 12, kalin=True)
        satir.config(wraplength=255, justify="left")   # sigmazsa alt satira gecsin
        satir.pack(anchor="w", pady=(6, 0))
    w["icerik_tahmin"] = yazi(ic, "", 12, SOLUK, kalin=True)   # tahmin var mi yok mu
    w["icerik_tahmin"].config(wraplength=255, justify="left")
    w["icerik_tahmin"].pack(anchor="w", pady=(6, 0))

    butonlar = tk.Frame(ic, bg=KART)
    butonlar.pack(anchor="w", pady=(18, 0))
    buton(butonlar, metin("pdf_olustur"), pdf_olustur, ana=True).pack(side="left", padx=(0, 10))
    buton(butonlar, metin("onizle"), rapor_onizle).pack(side="left")

    # Sag: 1. sayfanin onizlemesi
    tuval, w["onizleme_alan"] = kart(govde, boyut="esnek")
    tuval.pack(side="left", fill="both", expand=True, padx=7)
    bos_mesaj(w["onizleme_alan"], metin("rapor_bos"))


def rapor_kutularini_sakla():
    """Rapor kutularindaki yazilari durum sozlugune kaydeder."""
    durum["rapor_baslik"] = w["rapor_baslik"].get().strip()
    if durum["rapor_baslik"] == metin("rapor_varsayilan_baslik"):
        durum["rapor_baslik"] = ""           # degistirilmemis varsayilan baslik: dil degisince yeni dilde gelsin
    durum["hazirlayan"] = w["hazirlayan"].get().strip()
    durum["kime"] = w["kime"].get().strip()


def rapor_bilgisi():
    """Rapor modulunun ihtiyac duydugu her seyi tek sozlukte toplar."""
    rapor_kutularini_sakla()
    baslik = durum["rapor_baslik"]
    if baslik == "":
        baslik = metin("rapor_varsayilan_baslik")   # baslik bos birakildiysa
    return {"veri": durum["veri"], "kaynak": kaynak_adi(), "baslik": baslik,
            "hazirlayan": durum["hazirlayan"], "kime": durum["kime"], "tarih": rapor.bugun(),
            "tahmin": durum["son_tahmin"]}


def rapor_onizle(olay=None):
    """Raporun 1. sayfasini olusturur ve sag taraftaki kutuda kucuk bir resim olarak gosterir."""
    if durum["son_tahmin"] is None:
        w["icerik_tahmin"].config(text=metin("icerik_tahmin_yok"))
    else:
        w["icerik_tahmin"].config(text=metin("icerik_tahmin_var"))
    if durum["veri"] is None:
        return                               # veri yoksa bos mesaj kalsin

    mesgul(True)
    alan = w["onizleme_alan"]
    alan.update_idletasks()                  # kutunun boyutu hesaplansin
    yukseklik = alan.winfo_height() - 10     # resim kutunun yuksekligi kadar olsun (biraz pay birak)
    if yukseklik < 200:
        yukseklik = 600                      # kutu henuz cizilmediyse makul bir boy
    sayfa = rapor.ilk_sayfa(rapor_bilgisi())
    bellek = io.BytesIO()                    # resmi dosya yerine bellege yaz
    sayfa.savefig(bellek, format="png", dpi=yukseklik / rapor.A4_YUKSEKLIK)  # dpi: inc basina nokta
    resim = tk.PhotoImage(data=base64.b64encode(bellek.getvalue()))
    temizle(alan)
    etiket = tk.Label(alan, image=resim, bg=KART)
    etiket.place(relx=0.5, rely=0.5, anchor="center")   # resmi kutunun ortasina koy
    w["onizleme_resmi"] = resim              # resmi sakla, yoksa Python siler ve ekran bos kalir
    mesgul(False)


def pdf_olustur(olay=None):
    """Kullaniciya kayit yeri sorar, 3 sayfalik PDF'i yazar ve acar."""
    if durum["veri"] is None:
        messagebox.showwarning(metin("veri_yok"), metin("once_veri"))
        return
    yol = filedialog.asksaveasfilename(title=metin("pdf_kaydet_baslik"), defaultextension=".pdf",
                                       initialfile="yuk_raporu.pdf", initialdir=os.path.expanduser("~"),
                                       filetypes=[("PDF", "*.pdf")])
    if yol == "":
        return                               # kullanici vazgecti
    mesgul(True)
    rapor.pdf_kaydet(yol, rapor_bilgisi())
    mesgul(False)
    bildir(metin("pdf_kaydedildi") + " " + os.path.basename(yol))
    webbrowser.open("file://" + os.path.abspath(yol))   # PDF'i varsayilan programla ac


# ============================================================== 9) Arayuzu kurma ve baslatma
def tablo_stili():
    """Tablo (ttk.Treeview) ve kaydirma cubugunu kartlarla ayni renklere boyar."""
    stil = ttk.Style()
    stil.theme_use("clam")                   # renk degistirmeye izin veren sade tema
    stil.configure("Treeview", background=KART, fieldbackground=KART, foreground=BEYAZ,
                   rowheight=30, font=(FONT, 13), borderwidth=0)
    stil.configure("Treeview.Heading", background=KART, foreground=BASLIK, relief="flat",
                   font=(FONT, 11, "bold"), borderwidth=0)
    stil.map("Treeview", background=[("selected", ACIK)], foreground=[("selected", BEYAZ)])
    stil.map("Treeview.Heading", background=[("active", KART)])
    stil.layout("Treeview", [("Treeview.treearea", {"sticky": "nswe"})])  # tablonun dis cercevesini kaldir
    stil.layout("Vertical.TScrollbar", [("Vertical.Scrollbar.trough", {"sticky": "ns", "children":
                [("Vertical.Scrollbar.thumb", {"expand": 1, "sticky": "nswe"})]})])  # oksuz ince cubuk
    stil.configure("Vertical.TScrollbar", troughcolor=KART, background=ACIK, bordercolor=KART,
                   lightcolor=ACIK, darkcolor=ACIK, width=8)


def arayuzu_kur():
    """Butun arayuzu secili dilde bastan kurar. Dil degisince de bu fonksiyon cagrilir;
    veri, secimler ve son tahmin durum sozlugunde durdugu icin geri yuklenir."""
    pencere = w["pencere"]
    temizle(pencere)                         # varsa eski arayuzu sil
    pencere.title(metin("pencere_basligi"))

    menu = tk.Frame(pencere, bg=SIYAH, width=280)
    menu.pack(side="left", fill="y")
    menu.pack_propagate(False)               # menu genisligi icerige gore degismesin, 280 kalsin
    icerik = tk.Frame(pencere, bg=ZEMIN)
    icerik.pack(side="left", fill="both", expand=True)
    sol_menu_kur(menu)

    # Bes sayfa ayni yere ust uste konur; gosterilecek olan tkraise() ile one alinir
    for anahtar in SAYFALAR:
        sayfa = tk.Frame(icerik, bg=ZEMIN, padx=29, pady=24)
        sayfa.place(relwidth=1, relheight=1)     # icerik alaninin tamamini kapla
        w["sayfa_" + anahtar] = sayfa
    veri_sayfasi_kur(w["sayfa_veri"])
    kesif_sayfasi_kur(w["sayfa_kesif"])
    tahmin_sayfasi_kur(w["sayfa_tahmin"])
    rehber_sayfasi_kur(w["sayfa_rehber"])
    rapor_sayfasi_kur(w["sayfa_rapor"])
    dil_secici_kur(icerik)

    # Onceki durumu geri yukle (dil degistiyse veri ve tahmin kaybolmasin)
    if durum["veri"] is not None:
        veriyi_goster()
        tahmin_sifirla()
        if durum["girdiler"] is not None:
            kutuya_yaz(w["tarih"], durum["girdiler"][0])
            kutuya_yaz(w["saat"], durum["girdiler"][1])
            kutuya_yaz(w["sicaklik"], durum["girdiler"][2])
            tahmin_et()
    sayfayi_goster(durum["sayfa"])


def main():
    pencere = tk.Tk(className="Yuk Tahmini")   # className: Linux'ta pencere grubunun adi
    pencere.configure(bg=ZEMIN)
    w["pencere"] = pencere

    # Pencere boyutu ekrana gore: buyuk ekranda 1440 x 880, kucuk ekranda ekrana sigacak kadar
    ekran_genislik = pencere.winfo_screenwidth()
    ekran_yukseklik = pencere.winfo_screenheight()
    genislik = min(1440, ekran_genislik - 60)
    yukseklik = min(880, ekran_yukseklik - 120)   # ust menu cubugu ve Dock/gorev cubugu icin pay
    if ekran_yukseklik < 1000:
        durum["kucuk_ekran"] = True
    if genislik < 1400:
        durum["dar_ekran"] = True
    pencere.geometry(str(genislik) + "x" + str(yukseklik) + "+20+20")   # "1440x880+20+20"
    pencere.minsize(min(1200, genislik), min(660, yukseklik))

    # Uygulama simgesi (Dock'ta / gorev cubugunda siyah kare icinde beyaz Y)
    w["ikon"] = tk.PhotoImage(file=os.path.join(KLASOR, "ikon.png"))
    pencere.iconphoto(True, w["ikon"])       # True: bu programin butun pencereleri bu simgeyi kullansin
    tablo_stili()
    arayuzu_kur()
    pencere.protocol("WM_DELETE_WINDOW", pencere.quit)   # kapatma dugmesi programi duzgunce bitirsin
    pencere.mainloop()                       # pencereyi acik tut, tiklamalari bekle
    pencere.destroy()


if __name__ == "__main__":                   # bu dosya dogrudan calistirildiysa main() calissin
    main()
