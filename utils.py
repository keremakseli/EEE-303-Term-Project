# utils.py
# Kullanicinin yazdigi degerleri kontrol eden ve sayi/tarih yazdiran yardimci fonksiyonlar.
# Kontrol fonksiyonlari sorun yoksa "" (bos yazi), sorun varsa hata mesajini dondurur.

from datetime import datetime

from metinler import metin


def sayi_mi(yazi):
    """Yazi gecerli bir sayi mi? '12', '-3.5', '0,7' -> True;  'abc', '1.2.3' -> False"""
    yazi = yazi.strip().replace(",", ".")  # bosluklari at, Turkce virgulu noktaya cevir
    if yazi.startswith("-"):               # basta eksi isareti olabilir
        yazi = yazi[1:]                    # eksiyi at, geri kalanina bak
    if yazi == "" or yazi == ".":          # hic rakam yoksa sayi degildir
        return False
    nokta_sayisi = 0
    for karakter in yazi:                  # her karakteri tek tek kontrol et
        if karakter == ".":
            nokta_sayisi = nokta_sayisi + 1
        elif not karakter.isdigit():       # rakam da nokta da degilse sayi olamaz
            return False
    return nokta_sayisi <= 1               # en fazla bir ondalik nokta olabilir


def sayiya_cevir(yazi):
    """'0,7' gibi bir yaziyi 0.7 sayisina cevirir (once sayi_mi ile kontrol edilmeli)."""
    return float(yazi.strip().replace(",", "."))


def sayi_kontrol(yazi, alt, ust, alan):
    """Yazi alt ile ust arasinda bir sayi mi? Sorun yoksa "", varsa hata mesaji."""
    if yazi.strip() == "":
        return metin("hata_bos").format(alan=alan)
    if not sayi_mi(yazi):
        return metin("hata_sayi").format(alan=alan)
    deger = sayiya_cevir(yazi)
    if deger < alt or deger > ust:
        return metin("hata_aralik").format(alan=alan, alt=alt, ust=ust)
    return ""


def tam_sayi_kontrol(yazi, alt, ust, alan):
    """sayi_kontrol ile ayni; ek olarak 3.5 gibi ondalikli sayiyi kabul etmez."""
    hata = sayi_kontrol(yazi, alt, ust, alan)
    if hata != "":
        return hata
    deger = sayiya_cevir(yazi)
    if deger != int(deger):                # 3.5 != 3 oldugu icin ondalikli demektir
        return metin("hata_tam_sayi").format(alan=alan)
    return ""


def tam_sayilar(parcalar):
    """['31', '12', '2024'] -> [31, 12, 2024].  Icinde rakam olmayan parca varsa None."""
    sayilar = []
    for parca in parcalar:
        parca = parca.strip()
        if parca == "" or not parca.isdigit():
            return None
        sayilar.append(int(parca))
    return sayilar


def ayin_gun_sayisi(ay, yil):
    """Bir ayin kac gun cektigini dondurur (Subat icin artik yila bakar)."""
    if ay == 2:
        if yil % 4 == 0 and (yil % 100 != 0 or yil % 400 == 0):  # artik yil kurali
            return 29
        return 28
    if ay == 4 or ay == 6 or ay == 9 or ay == 11:
        return 30
    return 31


def tarih_olustur(gun, ay, yil, saat, dakika):
    """Parcalar gecerli bir tarihse datetime, degilse (orn. 31 Subat) None dondurur."""
    if ay < 1 or ay > 12:
        return None
    if gun < 1 or gun > ayin_gun_sayisi(ay, yil):
        return None
    if saat < 0 or saat > 23 or dakika < 0 or dakika > 59:
        return None
    return datetime(yil, ay, gun, saat, dakika)


def tarih_coz(yazi):
    """Formdaki '31.12.2024' yazisini tarihe cevirir; okunamazsa None."""
    sayilar = tam_sayilar(yazi.strip().split("."))  # noktalardan bol: gun, ay, yil
    if sayilar is None or len(sayilar) != 3:
        return None
    return tarih_olustur(sayilar[0], sayilar[1], sayilar[2], 0, 0)


def binlik(sayi):
    """Sayiyi yuvarlar ve binlik noktalarla yazar: 41250.7 -> '41.251'"""
    yazi = str(round(abs(sayi)))           # isaretsiz, tam sayiya yuvarlanmis hali
    sonuc = ""
    while len(yazi) > 3:                   # sagdan 3'er rakam ayirip basina nokta koy
        sonuc = "." + yazi[-3:] + sonuc
        yazi = yazi[:-3]
    sonuc = yazi + sonuc
    if sayi < 0:
        sonuc = "-" + sonuc
    return sonuc


def ondalik(sayi):
    """Sayiyi virgulden sonra tek basamakla yazar: 3.14159 -> '3.1'"""
    return str(round(sayi, 1))


def tarih_yaz(tarih):
    """Tarihi ekrandaki bicimde yazar: 31.12.2024 18:00"""
    return tarih.strftime("%d.%m.%Y %H:%M")  # %d gun, %m ay, %Y yil, %H saat, %M dakika
