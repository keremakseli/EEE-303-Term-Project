# data.py
# Veri katmani: sentetik veri uretme, CSV okuma/yazma ve veri ozeti.
# Her kayit bir sozluktur. Butun veri, bu sozluklerin saat sirasina gore dizildigi bir listedir:
# {"tarih": datetime, "saat": 14, "gun": 2, "hafta_sonu": False, "sicaklik": 31.5, "yuk": 41250.0}

import math                                  # sinus ve pi icin
import random                                # rastgele gurultu icin
from datetime import datetime, timedelta     # tarih ve "x saat sonra" hesaplari icin

import utils
from metinler import metin

# Saat basina yuk carpani: gece 04:00 en dusuk, aksam 20:00 civari en yuksek (puant)
SAAT_PROFILI = [
    0.80, 0.76, 0.73, 0.71, 0.70, 0.72,   # 00-05
    0.78, 0.87, 0.96, 1.01, 1.03, 1.04,   # 06-11
    1.02, 1.01, 1.02, 1.02, 1.03, 1.06,   # 12-17
    1.10, 1.13, 1.15, 1.12, 1.03, 0.90,   # 18-23
]
# Resmi tatiller (ay, gun): bu gunlerde yuk hafta sonu gibi dusuk olur
TATILLER = [(1, 1), (4, 23), (5, 1), (5, 19), (7, 15), (8, 30), (10, 29)]

BAZ_YUK = 33000.0          # MW, ortalama bir saatin yuku
ISITMA_KATSAYISI = 550.0   # 18 derecenin altindaki her derece icin eklenen MW (isitma)
SOGUTMA_KATSAYISI = 900.0  # 22 derecenin ustundeki her derece icin eklenen MW (klima)


def kayit_olustur(tarih, sicaklik, yuk):
    """Tarih, sicaklik ve yukten bir kayit sozlugu olusturur."""
    gun = tarih.weekday()                    # 0 = pazartesi ... 6 = pazar
    return {"tarih": tarih, "saat": tarih.hour, "gun": gun, "hafta_sonu": gun >= 5,
            "sicaklik": sicaklik, "yuk": yuk}


def sentetik_uret(gun_sayisi):
    """gun_sayisi x 24 saatlik yapay (ama gercekci) sicaklik ve yuk verisi uretir."""
    baslangic = datetime(2024, 1, 1)
    veri = []
    for i in range(gun_sayisi * 24):         # her saat icin bir kayit
        tarih = baslangic + timedelta(hours=i)

        # Sicaklik = 15 derece + yillik dalga (Temmuz'da en sicak) + gunluk dalga (15:00'te en sicak)
        yillik = math.sin(2 * math.pi * (tarih.timetuple().tm_yday - 105) / 365)  # tm_yday: yilin kacinci gunu
        gunluk = math.sin(2 * math.pi * (tarih.hour - 9) / 24)
        sicaklik = round(15 + 10 * yillik + 5 * gunluk + random.gauss(0, 1.5), 1)  # gauss: kucuk rastgele sapma

        yuk = BAZ_YUK * SAAT_PROFILI[tarih.hour]                     # saate gore temel yuk
        if tarih.weekday() >= 5 or (tarih.month, tarih.day) in TATILLER:
            yuk = yuk * 0.85                                         # hafta sonu ve tatilde %15 az
        if sicaklik < 18:
            yuk = yuk + ISITMA_KATSAYISI * (18 - sicaklik)           # soguk: isitma yuku
        if sicaklik > 22:
            yuk = yuk + SOGUTMA_KATSAYISI * (sicaklik - 22)          # sicak: klima yuku
        yuk = yuk + random.gauss(0, 500)                             # gercek hayattaki gibi gurultu

        veri.append(kayit_olustur(tarih, sicaklik, round(yuk, 1)))
    return veri


def csv_tarihi_coz(yazi):
    """CSV'deki '2024-01-31 14:00' veya '31.01.2024 14:00' yazisini tarihe cevirir; olmazsa None."""
    parcalar = yazi.strip().split(" ")       # ["2024-01-31", "14:00"]
    if len(parcalar) != 2:
        return None
    saat_dakika = utils.tam_sayilar(parcalar[1].split(":"))   # [14, 0] (saniye varsa 3. parca)
    if saat_dakika is None or len(saat_dakika) < 2:
        return None
    if "-" in parcalar[0]:                   # yil-ay-gun bicimi
        tarih = utils.tam_sayilar(parcalar[0].split("-"))
        if tarih is None or len(tarih) != 3:
            return None
        return utils.tarih_olustur(tarih[2], tarih[1], tarih[0], saat_dakika[0], saat_dakika[1])
    tarih = utils.tam_sayilar(parcalar[0].split("."))         # gun.ay.yil bicimi
    if tarih is None or len(tarih) != 3:
        return None
    return utils.tarih_olustur(tarih[0], tarih[1], tarih[2], saat_dakika[0], saat_dakika[1])


def kaydin_tarihi(kayit):
    """Siralama icin: kaydin tarihini dondurur (veri.sort bu fonksiyona gore siralar)."""
    return kayit["tarih"]


def csv_oku(yol):
    """CSV dosyasini okur. Uc deger dondurur: (veri, atlanan satir sayisi, hata mesaji).
    Hata yoksa hata mesaji "" olur. Bozuk satirlar atlanir ve sayilir."""
    dosya = open(yol, encoding="utf-8", errors="replace")   # bozuk karakter programi durdurmasin
    satirlar = dosya.read().splitlines()                    # dosyayi satir satir listeye al
    dosya.close()
    if len(satirlar) == 0:
        return [], 0, metin("hata_dosya_bos")

    # Ayirici: normalde virgul; Turkce Excel ise noktali virgul kullanir (ondalik virgulle: 1,5)
    ayirici = ","
    if ";" in satirlar[0]:
        ayirici = ";"
    # Ilk satir basliklardir: kucuk harfe cevir, bosluklari ve gorunmez BOM isaretini (\ufeff) at
    basliklar = satirlar[0].replace("\ufeff", "").replace(" ", "").lower().split(ayirici)
    if "tarih" not in basliklar or "sicaklik" not in basliklar or "yuk" not in basliklar:
        return [], 0, metin("hata_sutun")
    tarih_sira = basliklar.index("tarih")    # her bilginin kacinci sutunda oldugu
    sicaklik_sira = basliklar.index("sicaklik")
    yuk_sira = basliklar.index("yuk")

    veri = []
    gorulen = {}                             # okunan saatler; ayni saat iki kez gelirse bozuk sayilir
    atlanan = 0
    for satir in satirlar[1:]:               # baslik satirindan sonrakiler
        if satir.strip() == "":
            continue                         # bos satiri sessizce gec
        hucreler = satir.split(ayirici)
        if len(hucreler) != len(basliklar):
            atlanan = atlanan + 1            # eksik ya da fazla hucre
            continue
        tarih = csv_tarihi_coz(hucreler[tarih_sira])
        sicaklik_yazi = hucreler[sicaklik_sira]
        yuk_yazi = hucreler[yuk_sira]
        if tarih is None or not utils.sayi_mi(sicaklik_yazi) or not utils.sayi_mi(yuk_yazi):
            atlanan = atlanan + 1            # okunamayan tarih veya sayi
            continue
        sicaklik = utils.sayiya_cevir(sicaklik_yazi)
        yuk = utils.sayiya_cevir(yuk_yazi)
        if yuk <= 0 or sicaklik < -50 or sicaklik > 60 or tarih in gorulen:
            atlanan = atlanan + 1            # mantiksiz deger veya tekrar eden saat
            continue
        gorulen[tarih] = True
        veri.append(kayit_olustur(tarih, sicaklik, yuk))

    if len(veri) == 0:
        return [], atlanan, metin("hata_gecerli_satir_yok")
    veri.sort(key=kaydin_tarihi)             # dosya karisik sirada olabilir: tarihe gore sirala
    return veri, atlanan, ""


def csv_kaydet(veri, yol):
    """Veriyi tarih, sicaklik, yuk sutunlariyla CSV dosyasina yazar."""
    dosya = open(yol, "w", encoding="utf-8")
    dosya.write("tarih,sicaklik,yuk\n")      # baslik satiri
    for kayit in veri:
        tarih = kayit["tarih"].strftime("%Y-%m-%d %H:%M")
        dosya.write(tarih + "," + str(kayit["sicaklik"]) + "," + str(kayit["yuk"]) + "\n")
    dosya.close()


def veri_ozeti(veri):
    """Ozet kartlari icin: kayit sayisi, tarih araligi, eksik saat, yuk ve sicaklik istatistikleri."""
    toplam_yuk = 0
    yuk_min = veri[0]["yuk"]                 # ilk kayitla basla, daha kucugunu/buyugunu bulunca degistir
    yuk_max = veri[0]["yuk"]
    sic_min = veri[0]["sicaklik"]
    sic_max = veri[0]["sicaklik"]
    for kayit in veri:
        toplam_yuk = toplam_yuk + kayit["yuk"]
        if kayit["yuk"] < yuk_min:
            yuk_min = kayit["yuk"]
        if kayit["yuk"] > yuk_max:
            yuk_max = kayit["yuk"]
        if kayit["sicaklik"] < sic_min:
            sic_min = kayit["sicaklik"]
        if kayit["sicaklik"] > sic_max:
            sic_max = kayit["sicaklik"]

    # Ilk ve son kayit arasinda olmasi gereken saat sayisi - eldeki kayit = eksik saat
    olmasi_gereken = int((veri[-1]["tarih"] - veri[0]["tarih"]).total_seconds() / 3600) + 1
    return {"kayit": len(veri), "baslangic": veri[0]["tarih"], "bitis": veri[-1]["tarih"],
            "eksik_saat": olmasi_gereken - len(veri), "yuk_ort": toplam_yuk / len(veri),
            "yuk_min": yuk_min, "yuk_max": yuk_max, "sic_min": sic_min, "sic_max": sic_max}
