# plots.py
# Butun grafikler. Her cizim fonksiyonu kendisine verilen "eksen"e (grafik alanina) cizer.
# Ayni fonksiyonlar hem uygulamada (koyu tema) hem PDF raporunda (acik tema) kullanilir.
# Renkler siyah-beyaz tonlarindadir.

import sys

import matplotlib
from matplotlib.dates import DateFormatter   # x eksenindeki tarihlerin yazilis bicimi
from matplotlib.figure import Figure

import utils
from metinler import metin

# Iki tema, ikisinde de grafikler renkli (Apple'in sistem renkleri):
#   "koyu": uygulama, koyu zemin icin parlak tonlar.
#   "acik": PDF raporu, beyaz kagit icin biraz daha koyu tonlar.
# Renklerin gorevleri:  ana = hafta ici / yuk cizgisi,  yan = hafta sonu,  sicaklik = sicaklik cizgisi,
#   son48 = tahmin grafigindeki gercek yuk,  bant = en dusuk yuk bolgesi,  cizgi = izgara ve ince cizgiler
TEMALAR = {
    "koyu": {"zemin": "#2C2C2E", "cizgi": "#FFFFFF", "yazi": "#FFFFFF", "soluk": "#AEAEB2",
             "ana": "#0A84FF", "yan": "#FF9F0A", "sicaklik": "#FF453A", "son48": "#64D2FF",
             "bant": "#30D158", "renk_haritasi": "plasma", "en_koyu": -3, "en_acik": 23,
             "dunku": "#FF9F0A", "haftalik": "#BF5AF2", "regresyon": "#30D158", "orman": "#FF375F"},
    "acik": {"zemin": "#F5F5F7", "cizgi": "#1C1C1E", "yazi": "#1C1C1E", "soluk": "#6E6E73",
             "ana": "#007AFF", "yan": "#FF9500", "sicaklik": "#FF3B30", "son48": "#0071A4",
             "bant": "#34C759", "renk_haritasi": "plasma", "en_koyu": -3, "en_acik": 28,
             "dunku": "#FF9500", "haftalik": "#AF52DE", "regresyon": "#34C759", "orman": "#FF2D55"},
}
R = {}                                       # su anki temanin renkleri (tema_sec doldurur)

# Modeller hem renkle hem isaret sekliyle ayrilir (PDF'te renk olmadigi icin sekil de gerekli).
# Arayuzdeki model kartlari da ayni sembol ve rengi kullanir.
MODEL_ISARET = {"dunku": "s", "haftalik": "^", "regresyon": "o", "orman": "D"}   # kare, ucgen, daire, elmas
MODEL_SEMBOL = {"dunku": "■", "haftalik": "▲", "regresyon": "●", "orman": "◆"}

# Grafik yazi tipi isletim sistemine gore (main.py'deki FONT gibi)
YAZI_TIPI = "DejaVu Sans"
if sys.platform == "darwin":
    YAZI_TIPI = "Helvetica Neue"
elif sys.platform == "win32":
    YAZI_TIPI = "Segoe UI"


def tema_sec(ad):
    """Grafik temasini secer: "koyu" (uygulama) veya "acik" (PDF raporu)."""
    for anahtar in TEMALAR[ad]:              # secilen temanin renklerini R'ye kopyala
        R[anahtar] = TEMALAR[ad][anahtar]
    matplotlib.rcParams.update({             # matplotlib'in genel ayarlari: zemin, yazi, izgara
        "font.family": YAZI_TIPI, "font.size": 10, "text.color": R["yazi"],
        "figure.facecolor": R["zemin"], "axes.facecolor": R["zemin"], "axes.edgecolor": R["zemin"],
        "axes.labelcolor": R["soluk"], "axes.titlesize": 13, "axes.titleweight": "bold",
        "axes.titlelocation": "left", "axes.titlepad": 14, "axes.grid": True,
        "grid.color": R["cizgi"], "grid.alpha": 0.12, "xtick.color": R["soluk"],
        "ytick.color": R["soluk"], "xtick.major.size": 0, "ytick.major.size": 0,
        "legend.frameon": False, "legend.labelcolor": R["yazi"],
    })


tema_sec("koyu")                             # uygulama koyu temayla baslar


def yeni_grafik():
    """Uygulama icin bos bir grafik ve cizim alani (eksen) olusturur."""
    figur = Figure(layout="constrained")     # constrained: grafik kutuya sigacak sekilde kendini ayarlar
    return figur, figur.add_subplot()


def ortalama(veri, anahtar, alan):
    """Kayitlari anahtara gore gruplar, her grubun ortalamasini bulur.
    Ornek: ortalama(veri, "saat", "yuk") -> ([0, 1, ..., 23], [27500.0, 26900.0, ...])"""
    toplam = {}
    adet = {}
    for kayit in veri:
        if anahtar == "tarih":
            grup = kayit["tarih"].date()     # saati at, sadece gunu al (gun gun gruplamak icin)
        elif anahtar == "ay":
            grup = kayit["tarih"].month      # 1 = Ocak ... 12 = Aralik
        else:
            grup = kayit[anahtar]
        if grup not in toplam:               # yeni grup: sayaclari sifirdan baslat
            toplam[grup] = 0
            adet[grup] = 0
        toplam[grup] = toplam[grup] + kayit[alan]
        adet[grup] = adet[grup] + 1

    gruplar = sorted(toplam)                 # gruplari kucukten buyuge sirala
    ortalamalar = []
    for grup in gruplar:
        ortalamalar.append(toplam[grup] / adet[grup])
    return gruplar, ortalamalar


def yuzde_fark(buyuk, kucuk):
    """kucuk, buyukten yuzde kac dusuk? Ornek: 100 ve 90 -> "10.0" """
    return utils.ondalik((buyuk - kucuk) / buyuk * 100)


def hafta_ici_sonu(veri):
    """Hafta ici ve hafta sonu ortalama yukunu dondurur."""
    gun_tipleri, yukler = ortalama(veri, "hafta_sonu", "yuk")   # gruplar: [False, True]
    return yukler[0], yukler[-1]


def en_dusuk_yuk_araligi(veri):
    """Yukun en dusuk oldugu 2 derecelik sicaklik araligini bulur, alt sinirini dondurur.
    Saatler yerine GUNLUK ortalamalara bakilir: boylece "gece hem soguk hem yuk dusuk" etkisi
    karismaz. En az 5 gun icermeyen araliklar sayilmaz (veri cok kisaysa 1 gun yeter)."""
    gunler, gunluk_yuk = ortalama(veri, "tarih", "yuk")
    gunler, gunluk_sicaklik = ortalama(veri, "tarih", "sicaklik")
    toplam = {}
    adet = {}
    for i in range(len(gunler)):
        alt = int(gunluk_sicaklik[i] // 2) * 2  # // tam bolme: 23.4 -> 22 (22-24 araligi)
        if alt not in toplam:
            toplam[alt] = 0
            adet[alt] = 0
        toplam[alt] = toplam[alt] + gunluk_yuk[i]
        adet[alt] = adet[alt] + 1
    en_az_gun = 5
    if len(gunler) < 20:
        en_az_gun = 1                        # birkac gunluk veride her araligi say
    en_iyi = None
    for alt in toplam:
        if adet[alt] >= en_az_gun:
            if en_iyi is None or toplam[alt] / adet[alt] < toplam[en_iyi] / adet[en_iyi]:
                en_iyi = alt
    return en_iyi


def aciklama(grafik, veri):
    """Grafigin altina yazilacak, VERIDEN HESAPLANAN kisa aciklama (sabit cumle degil)."""
    hafta_ici, hafta_sonu = hafta_ici_sonu(veri)
    if grafik == "profil":
        hafta_ici_kayitlari = []
        for kayit in veri:
            if not kayit["hafta_sonu"]:
                hafta_ici_kayitlari.append(kayit)
        if len(hafta_ici_kayitlari) == 0:
            hafta_ici_kayitlari = veri       # veri yalnizca hafta sonuysa hepsine bak
        saatler, yukler = ortalama(hafta_ici_kayitlari, "saat", "yuk")
        en_dusuk = saatler[yukler.index(min(yukler))]   # ortalamasi en kucuk olan saat
        en_yuksek = saatler[yukler.index(max(yukler))]
        return metin("aciklama_profil").format(dusuk=en_dusuk, yuksek=en_yuksek,
                                               yuzde=yuzde_fark(hafta_ici, hafta_sonu))
    if grafik == "sicaklik":
        alt = en_dusuk_yuk_araligi(veri)
        return metin("aciklama_sicaklik").format(alt=alt, ust=alt + 2)
    if grafik == "gunler":
        return metin("aciklama_gunler").format(ici=utils.binlik(hafta_ici), sonu=utils.binlik(hafta_sonu),
                                               yuzde=yuzde_fark(hafta_ici, hafta_sonu))
    aylar, yukler = ortalama(veri, "ay", "yuk")      # yillik seyir: aylik ortalamalar
    en_yuksek = aylar[yukler.index(max(yukler))]
    en_dusuk = aylar[yukler.index(min(yukler))]
    return metin("aciklama_yillik").format(yuksek_ay=metin("aylar")[en_yuksek - 1], yuksek=utils.binlik(max(yukler)),
                                           dusuk_ay=metin("aylar")[en_dusuk - 1], dusuk=utils.binlik(min(yukler)))


def gunluk_profil(eksen, veri):
    """Saat basina ortalama yuk: hafta ici duz cizgi, hafta sonu kesikli cizgi."""
    hafta_ici = []
    hafta_sonu = []
    for kayit in veri:                       # kayitlari ikiye ayir
        if kayit["hafta_sonu"]:
            hafta_sonu.append(kayit)
        else:
            hafta_ici.append(kayit)

    saatler, yukler = ortalama(hafta_ici, "saat", "yuk")
    eksen.plot(saatler, yukler, color=R["ana"], linewidth=2.5, label=metin("hafta_ici"))
    saatler, yukler = ortalama(hafta_sonu, "saat", "yuk")
    eksen.plot(saatler, yukler, color=R["yan"], linewidth=2.5, linestyle="--", label=metin("hafta_sonu"))

    eksen.set_title(metin("grafik_profil"))
    eksen.set_xlabel(metin("eksen_saat"))
    eksen.set_ylabel(metin("eksen_ortalama_yuk"))
    eksen.set_xticks(range(0, 24, 3))        # x ekseninde 0, 3, 6 ... 21
    eksen.legend()


def sicaklik_yuk(eksen, veri):
    """Her saat bir nokta: x = sicaklik, y = yuk. Noktanin tonu saati gosterir. Sonuc U seklinde."""
    sicakliklar = []
    yukler = []
    saatler = []
    for kayit in veri:
        sicakliklar.append(kayit["sicaklik"])
        yukler.append(kayit["yuk"])
        saatler.append(kayit["saat"])

    # Renk haritasi: her saat farkli bir renk tonu (gece mor, ogleden sonra sari). en_koyu / en_acik:
    # haritanin zemine cok benzeyen ucu kullanilmiyor (koyu zeminde en koyu, beyazda en acik sari)
    noktalar = eksen.scatter(sicakliklar, yukler, c=saatler, cmap=R["renk_haritasi"],
                             vmin=R["en_koyu"], vmax=R["en_acik"], s=4, alpha=0.7)
    renk_cubugu = eksen.figure.colorbar(noktalar, ax=eksen, label=metin("eksen_saat"), shrink=0.8)
    renk_cubugu.outline.set_visible(False)
    renk_cubugu.set_ticks([0, 6, 12, 18, 23])   # cubukta yalnizca gercek saatler yazsin
    renk_cubugu.ax.set_ylim(0, 23)           # cubugun 0'in altindaki (kullanilmayan) kismini gosterme
    alt = en_dusuk_yuk_araligi(veri)         # yukun en dusuk oldugu 2 derecelik aralik
    eksen.axvspan(alt, alt + 2, color=R["bant"], alpha=0.12,
                  label=metin("en_dusuk_bolge").format(alt=alt, ust=alt + 2))

    eksen.set_title(metin("grafik_sicaklik"))
    eksen.set_xlabel(metin("eksen_sicaklik"))
    eksen.set_ylabel(metin("eksen_yuk"))
    eksen.legend(loc="upper center")


def gun_bazinda(eksen, veri):
    """Haftanin her gunu icin ortalama yuk (cubuk grafik). Hafta sonu farkli renkte."""
    gunler, yukler = ortalama(veri, "gun", "yuk")
    isimler = []
    renkler = []
    etiketler = []
    for i in range(len(gunler)):
        isimler.append(metin("gunler")[gunler[i]])  # 0 -> "Pzt" / "Mon"
        etiketler.append(utils.binlik(yukler[i]))   # cubugun ustune yazilacak sayi
        if gunler[i] >= 5:
            renkler.append(R["yan"])         # cumartesi, pazar
        else:
            renkler.append(R["ana"])         # hafta ici

    cubuklar = eksen.bar(isimler, yukler, color=renkler, width=0.6)
    eksen.bar_label(cubuklar, labels=etiketler, padding=4, fontsize=9, color=R["yazi"])
    eksen.set_ylim(min(yukler) * 0.9, max(yukler) * 1.05)  # y ekseni sifirdan baslamasin: farklar gorunsun
    eksen.set_title(metin("grafik_gunler"))
    eksen.set_ylabel(metin("eksen_ortalama_yuk"))
    eksen.grid(axis="x", visible=False)      # dikey izgara cizgilerini kapat


def yillik_seyir(eksen, veri):
    """Gunluk ortalama yuk (duz cizgi, sol eksen) ve sicaklik (kesikli cizgi, sag eksen)."""
    gunler, yukler = ortalama(veri, "tarih", "yuk")
    gunler2, sicakliklar = ortalama(veri, "tarih", "sicaklik")

    eksen.plot(gunler, yukler, color=R["ana"], linewidth=1.6)
    eksen.set_ylabel(metin("eksen_yuk"), color=R["ana"])   # eksen yazisi cizgiyle ayni renkte
    eksen2 = eksen.twinx()                   # ayni x ekseni, sagda ikinci bir y ekseni
    eksen2.plot(gunler2, sicakliklar, color=R["sicaklik"], linewidth=1.2, linestyle="--")
    eksen2.set_ylabel(metin("eksen_sicaklik"), color=R["sicaklik"])
    eksen2.grid(False)

    eksen.set_title(metin("grafik_yillik"))
    eksen.xaxis.set_major_formatter(DateFormatter("%m.%Y"))  # tarihleri "01.2024" diye yaz
    eksen.tick_params(axis="x", labelrotation=30)  # tarih yazilarini egik yaz, ust uste binmesin


def tahmin_grafigi(eksen, veri, hedef, tahminler):
    """Son 48 saatin gercek yuku (cizgi) ve hedef saat icin her modelin tahmini (isaret)."""
    tarihler = []
    yukler = []
    for kayit in veri[-48:]:                 # listenin son 48 elemani = son 48 saat
        tarihler.append(kayit["tarih"])
        yukler.append(kayit["yuk"])
    eksen.plot(tarihler, yukler, color=R["son48"], linewidth=2, label=metin("son_48_saat"))

    for model_adi in tahminler:              # her model icin bir isaret
        eksen.scatter(hedef["tarih"], tahminler[model_adi], s=90, zorder=3,
                      marker=MODEL_ISARET[model_adi], color=R[model_adi],
                      edgecolors=R["zemin"], linewidths=1.5, label=metin("model_" + model_adi))
    eksen.axvline(veri[-1]["tarih"], color=R["cizgi"], alpha=0.35, linestyle=":", linewidth=1)  # verinin bittigi an

    eksen.set_title(metin("grafik_tahmin"))
    eksen.set_ylabel(metin("eksen_yuk"))
    # Altta bos bir serit ac ve aciklamayi (legend) oraya koy; cizgi ve isaretlerle cakismasin
    en_kucuk = min(yukler)
    en_buyuk = max(yukler)
    for model_adi in tahminler:
        en_kucuk = min(en_kucuk, tahminler[model_adi])
        en_buyuk = max(en_buyuk, tahminler[model_adi])
    aralik = en_buyuk - en_kucuk
    eksen.set_ylim(en_kucuk - aralik * 0.55, en_buyuk + aralik * 0.08)
    eksen.legend(loc="lower center", ncol=3, fontsize=9)
    eksen.xaxis.set_major_formatter(DateFormatter("%d.%m %H:00"))  # "31.12 18:00"
    eksen.tick_params(axis="x", labelrotation=30)
