# rapor.py
# Verilerden 3 sayfalik, A4 boyutunda PDF rapor uretir. Sayfalarda yalnizca verilerden
# hesaplanan sayilar ve grafikler var. PDF'i matplotlib'in PdfPages araci yazar.
#
# Sayfanin uzerindeki konumlar 0 ile 1 arasi oranlarla verilir:
#   x = 0 sol kenar, x = 1 sag kenar,   y = 0 alt kenar, y = 1 ust kenar.

from datetime import datetime

from matplotlib.backends.backend_pdf import PdfPages   # birden cok sayfayi tek PDF'e yazar
from matplotlib.figure import Figure
from matplotlib.lines import Line2D                    # duz cizgi
from matplotlib.patches import FancyBboxPatch          # koseleri yuvarlak kutu

import data
import plots
import utils
from metinler import metin

A4_GENISLIK = 8.27       # inc
A4_YUKSEKLIK = 11.69     # inc
SOL = 0.07               # sayfanin sol boslugu
GENIS = 0.86             # icerigin genisligi (soldan saga 0.07 ile 0.93 arasi)
SIYAH = "#1C1C1E"
SOLUK = "#6E6E73"
KUTU = "#F5F5F7"         # acik gri kutular
CIZGI = "#D1D1D6"


# ============================================================== Sayfa parcalari
def yeni_sayfa():
    """Beyaz, bos bir A4 sayfa olusturur."""
    return Figure(figsize=(A4_GENISLIK, A4_YUKSEKLIK), facecolor="white")


def yazi(sayfa, x, y, icerik, boyut, renk=SIYAH, kalin=False, yatay="left"):
    """Sayfaya yazi koyar. yatay: "left" sola, "right" saga, "center" ortaya hizalar."""
    agirlik = "normal"
    if kalin:
        agirlik = "bold"
    sayfa.text(x, y, icerik, fontsize=boyut, color=renk, fontweight=agirlik, ha=yatay, va="center")


def kutu(sayfa, x, y, genislik, yukseklik, renk):
    """Sayfaya koseleri yuvarlak, dolgulu bir kutu cizer."""
    sekil = FancyBboxPatch((x, y), genislik, yukseklik, boxstyle="round,pad=0,rounding_size=0.015",
                           mutation_aspect=A4_GENISLIK / A4_YUKSEKLIK,  # koseler sayfada daire gibi dursun
                           transform=sayfa.transFigure, facecolor=renk, edgecolor="none",
                           zorder=-1)        # zorder=-1: kutu grafigin arkasinda kalsin, ustunu ortmesin
    sayfa.add_artist(sekil)


def ust_bant(sayfa, rapor_tarihi):
    """Her sayfanin ustu: logo (siyah kare, beyaz Y), uygulama adi, tarih ve ince bir cizgi."""
    kutu(sayfa, SOL, 0.935, 0.045, 0.032, SIYAH)                       # logo karesi
    yazi(sayfa, SOL + 0.0225, 0.951, "Y", 14, "white", kalin=True, yatay="center")
    yazi(sayfa, SOL + 0.06, 0.958, metin("uygulama_adi"), 11, kalin=True)
    yazi(sayfa, SOL + 0.06, 0.942, metin("rapor_alt_baslik"), 8, SOLUK)
    yazi(sayfa, SOL + GENIS, 0.951, rapor_tarihi, 8, SOLUK, yatay="right")
    sayfa.add_artist(Line2D([SOL, SOL + GENIS], [0.92, 0.92], transform=sayfa.transFigure,
                            color=CIZGI, linewidth=0.8))


def alt_bilgi(sayfa, sayfa_no):
    """Her sayfanin alti: rapor aciklamasi ve sayfa numarasi."""
    yazi(sayfa, SOL, 0.03, metin("rapor_alt_bilgi"), 7, SOLUK)
    yazi(sayfa, SOL + GENIS, 0.03, metin("rapor_sayfa").format(no=sayfa_no), 7, SOLUK, yatay="right")


def gosterge(sayfa, x, y, baslik, deger, birim):
    """Kucuk gosterge kutusu: ustte kucuk baslik, altta buyuk deger ve birimi."""
    kutu(sayfa, x, y, 0.272, 0.08, KUTU)
    yazi(sayfa, x + 0.018, y + 0.058, baslik.upper(), 7, SOLUK, kalin=True)
    yazi(sayfa, x + 0.018, y + 0.025, deger, 17)
    yazi(sayfa, x + 0.254, y + 0.025, birim, 8, SOLUK, yatay="right")


def grafik_kutusu(sayfa, y, yukseklik, aciklama):
    """Gri kutu icinde bir grafik alani (eksen) acar, altina aciklama yazar. Ekseni dondurur."""
    kutu(sayfa, SOL, y, GENIS, yukseklik, KUTU)
    # Eksen kutunun icinde; kenarlarda eksen yazilari ve baslik icin bosluk birakiliyor
    eksen = sayfa.add_axes([SOL + 0.075, y + 0.05, GENIS - 0.145, yukseklik - 0.1])
    yazi(sayfa, SOL, y - 0.014, aciklama, 8, SOLUK)
    return eksen


# ============================================================== Sayfalar
def ozet_sayfasi(bilgi):
    """1. sayfa: baslik, rapor bilgileri, 6 gosterge ve gunluk yuk profili."""
    veri = bilgi["veri"]
    ozet = data.veri_ozeti(veri)
    sayfa = yeni_sayfa()
    ust_bant(sayfa, bilgi["tarih"])

    yazi(sayfa, SOL, 0.875, bilgi["baslik"], 24, kalin=True)
    kisiler = ""                             # "Hazirlayan: X · Kime: Y" satiri (bos olanlar yazilmaz)
    if bilgi["hazirlayan"] != "":
        kisiler = metin("rapor_hazirlayan") + ": " + bilgi["hazirlayan"]
    if bilgi["kime"] != "":
        if kisiler != "":
            kisiler = kisiler + "   ·   "
        kisiler = kisiler + metin("rapor_kime") + ": " + bilgi["kime"]
    yazi(sayfa, SOL, 0.847, kisiler, 9, SOLUK)
    yazi(sayfa, SOL, 0.83, metin("rapor_donem").format(
        bas=ozet["baslangic"].strftime("%d.%m.%Y"), son=ozet["bitis"].strftime("%d.%m.%Y"),
        kaynak=bilgi["kaynak"]), 9, SOLUK)

    # 2 satir x 3 sutun gosterge kutusu
    sutunlar = [SOL, SOL + 0.294, SOL + 0.588]  # uc kutunun sol kenarlari
    gosterge(sayfa, sutunlar[0], 0.71, metin("rapor_ortalama"), utils.binlik(ozet["yuk_ort"]), "MW")
    gosterge(sayfa, sutunlar[1], 0.71, metin("rapor_en_yuksek"), utils.binlik(ozet["yuk_max"]), "MW")
    gosterge(sayfa, sutunlar[2], 0.71, metin("rapor_en_dusuk"), utils.binlik(ozet["yuk_min"]), "MW")
    gosterge(sayfa, sutunlar[0], 0.615, metin("ozet_kayit"), utils.binlik(ozet["kayit"]), metin("birim_saat"))
    gosterge(sayfa, sutunlar[1], 0.615, metin("rapor_eksik"), str(ozet["eksik_saat"]), metin("birim_saat"))
    gosterge(sayfa, sutunlar[2], 0.615, metin("ozet_sicaklik"),
             utils.ondalik(ozet["sic_min"]) + " / " + utils.ondalik(ozet["sic_max"]), "°C")

    eksen = grafik_kutusu(sayfa, 0.13, 0.45, plots.aciklama("profil", veri))
    plots.gunluk_profil(eksen, veri)
    alt_bilgi(sayfa, 1)
    return sayfa


def oruntu_sayfasi(bilgi):
    """2. sayfa: sicaklik - yuk iliskisi ve gunlere gore ortalama yuk."""
    veri = bilgi["veri"]
    sayfa = yeni_sayfa()
    ust_bant(sayfa, bilgi["tarih"])
    yazi(sayfa, SOL, 0.88, metin("rapor_oruntuler"), 18, kalin=True)
    eksen = grafik_kutusu(sayfa, 0.49, 0.35, plots.aciklama("sicaklik", veri))
    plots.sicaklik_yuk(eksen, veri)
    eksen = grafik_kutusu(sayfa, 0.08, 0.35, plots.aciklama("gunler", veri))
    plots.gun_bazinda(eksen, veri)
    alt_bilgi(sayfa, 2)
    return sayfa


def tahmin_sayfasi(bilgi):
    """3. sayfa: yillik seyir, ve Tahmin sayfasinda tahmin yapildiysa onun sonuclari."""
    veri = bilgi["veri"]
    sayfa = yeni_sayfa()
    ust_bant(sayfa, bilgi["tarih"])
    yazi(sayfa, SOL, 0.88, metin("rapor_seyir_tahmin"), 18, kalin=True)
    eksen = grafik_kutusu(sayfa, 0.57, 0.27, plots.aciklama("yillik", veri))
    plots.yillik_seyir(eksen, veri)

    tahmin = bilgi["tahmin"]
    if tahmin is None:                       # tahmin yapilmadiysa kisa bir bilgi kutusu
        kutu(sayfa, SOL, 0.42, GENIS, 0.08, KUTU)
        yazi(sayfa, SOL + 0.02, 0.46, metin("rapor_tahmin_yok"), 9, SOLUK)
    else:
        hedef = tahmin["hedef"]
        yazi(sayfa, SOL, 0.515, metin("rapor_tahmin_baslik").format(
            tarih=utils.tarih_yaz(hedef["tarih"]), sicaklik=utils.ondalik(hedef["sicaklik"])), 11, kalin=True)
        # Her model icin bir kutu: sembol + isim, tahmin edilen yuk
        x = SOL
        genislik = (GENIS - 0.03) / 4        # en fazla 4 kutu, aralarinda 0.01 bosluk
        for model_adi in tahmin["tahminler"]:
            kutu(sayfa, x, 0.41, genislik, 0.08, KUTU)
            # Grafikteki isaretin aynisi (kare, ucgen, daire, elmas), yaninda modelin adi
            sayfa.add_artist(Line2D([x + 0.022], [0.468], transform=sayfa.transFigure, linestyle="none",
                                    marker=plots.MODEL_ISARET[model_adi], markersize=5,
                                    color=plots.R[model_adi]))
            yazi(sayfa, x + 0.035, 0.468, metin("model_" + model_adi).upper(), 7, SOLUK, kalin=True)
            yazi(sayfa, x + 0.015, 0.435, utils.binlik(tahmin["tahminler"][model_adi]) + " MW", 14)
            x = x + genislik + 0.01
        eksen = grafik_kutusu(sayfa, 0.08, 0.30, metin("rapor_tahmin_aciklama"))
        plots.tahmin_grafigi(eksen, veri, hedef, tahmin["tahminler"])
    alt_bilgi(sayfa, 3)
    return sayfa


# ============================================================== Disaridan cagrilanlar
def ilk_sayfa(bilgi):
    """Onizleme icin yalnizca 1. sayfayi olusturur (acik temayla, sonra koyu temaya doner)."""
    plots.tema_sec("acik")
    sayfa = ozet_sayfasi(bilgi)
    plots.tema_sec("koyu")
    return sayfa


def pdf_kaydet(yol, bilgi):
    """Uc sayfayi olusturup tek bir PDF dosyasina yazar."""
    plots.tema_sec("acik")                   # rapor beyaz kagida basilabilsin: acik tema
    pdf = PdfPages(yol, metadata={"Title": bilgi["baslik"], "Author": bilgi["hazirlayan"]})
    pdf.savefig(ozet_sayfasi(bilgi))
    pdf.savefig(oruntu_sayfasi(bilgi))
    pdf.savefig(tahmin_sayfasi(bilgi))
    pdf.close()
    plots.tema_sec("koyu")                   # uygulamaya geri don


def bugun():
    """Raporun ustune yazilacak bugunun tarihi: 10.12.2026"""
    return datetime.now().strftime("%d.%m.%Y")
