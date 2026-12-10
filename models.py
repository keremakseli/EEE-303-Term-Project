# models.py
# Dort tahmin modeli. Hepsi ayni sekilde kullanilir:  tahmin(model_adi, hedef)
# hedef: yuku tahmin edilecek saatin kaydi (data.kayit_olustur ile yapilir, yuku bos birakilir).
# Modeller once hazirla(veri, orman_dahil) ile egitilir; sonuclar "egitim" sozlugunde saklanir.

import importlib.util                        # bir kutuphanenin yuklu olup olmadigini anlamak icin
from datetime import timedelta

import numpy as np                           # parabol uydurmak icin (polyfit)

from metinler import metin

# Rastgele orman icin sklearn kutuphanesi gerekir. find_spec kutuphanenin yuklu olup olmadigina bakar;
# yuklu degilse program yine calisir, sadece bu model kapali olur.
SKLEARN_VAR = importlib.util.find_spec("sklearn") is not None
if SKLEARN_VAR:
    from sklearn.ensemble import RandomForestRegressor

egitim = {
    "veri": None,        # hangi veriyle egitildi (veri degisince yeniden egitmek icin)
    "yukler": {},        # tarih -> yuk;  "24 saat onceki yuk ne?" sorusunu hizli cevaplar
    "katsayilar": {},    # (saat, hafta_sonu) -> parabolun [a, b, c] katsayilari
    "en_dusuk": {},      # (saat, hafta_sonu) -> egitimde gorulen en dusuk sicaklik
    "en_yuksek": {},     # (saat, hafta_sonu) -> egitimde gorulen en yuksek sicaklik
    "orman": None,       # egitilmis rastgele orman modeli
}


def onceki_yuk(hedef, kac_saat):
    """Hedeften kac_saat onceki gercek yuk. O saat veride yoksa None."""
    aranan = hedef["tarih"] - timedelta(hours=kac_saat)
    if aranan in egitim["yukler"]:
        return egitim["yukler"][aranan]
    return None


# ---------------------------------------------------------------- 1) Dunun tekrari (persistence)
def dunku_deger(hedef):
    """'Yarin bugunun aynisi olur': 24 saat onceki yuk."""
    return onceki_yuk(hedef, 24)


# ---------------------------------------------------------------- 2) Haftalik profil
def haftalik(hedef):
    """1, 2, 3 ve 4 hafta onceki ayni gun ve saatin yuklerinin ortalamasi."""
    toplam = 0
    adet = 0
    for hafta in range(1, 5):                # hafta = 1, 2, 3, 4
        yuk = onceki_yuk(hedef, 168 * hafta) # 168 saat = 1 hafta
        if yuk is not None:
            toplam = toplam + yuk
            adet = adet + 1
    if adet == 0:
        return dunku_deger(hedef)            # hic gecmis hafta yoksa dunku degeri kullan
    return toplam / adet


# ---------------------------------------------------------------- 3) Sicaklik regresyonu
def regresyon(hedef):
    """Hedefin (saat, hafta_sonu) grubunun parabolu:  yuk = a*T^2 + b*T + c  (T: sicaklik)"""
    grup = (hedef["saat"], hedef["hafta_sonu"])
    if grup not in egitim["katsayilar"]:
        return haftalik(hedef)               # bu grup icin yeterli veri yoksa

    # Egitimde hic gorulmemis bir sicaklikta parabol sacma sonuc verir;
    # bu yuzden sicakligi o grupta gorulen en dusuk ve en yuksek deger arasina sikistiriyoruz.
    sicaklik = hedef["sicaklik"]
    if sicaklik < egitim["en_dusuk"][grup]:
        sicaklik = egitim["en_dusuk"][grup]
    if sicaklik > egitim["en_yuksek"][grup]:
        sicaklik = egitim["en_yuksek"][grup]

    katsayi = egitim["katsayilar"][grup]
    return float(katsayi[0] * sicaklik * sicaklik + katsayi[1] * sicaklik + katsayi[2])


# ---------------------------------------------------------------- 4) Rastgele orman (bonus)
def orman_bilgileri(kayit):
    """Rastgele ormanin baktigi 4 bilgi: saat, gun, sicaklik, 24 saat onceki yuk."""
    dunku = onceki_yuk(kayit, 24)
    if dunku is None:
        return None
    return [kayit["saat"], kayit["gun"], kayit["sicaklik"], dunku]


def rastgele_orman(hedef):
    """Egitilmis rastgele orman modeliyle tahmin; 24 saat onceki veri yoksa None."""
    bilgiler = orman_bilgileri(hedef)
    if bilgiler is None:
        return None
    sonuc = egitim["orman"].predict([bilgiler])  # model bir liste alir, bir liste dondurur
    return float(sonuc[0])


# ---------------------------------------------------------------- Ortak fonksiyonlar
def tahmin(model_adi, hedef):
    """Adi verilen modeli calistirir. Model bu saati hesaplayamazsa None dondurur."""
    if model_adi == "dunku":
        return dunku_deger(hedef)
    if model_adi == "haftalik":
        return haftalik(hedef)
    if model_adi == "regresyon":
        return regresyon(hedef)
    return rastgele_orman(hedef)


def model_listesi(orman_dahil):
    """Calistirilacak modellerin adlari (ekrandaki isimleri metinler.py'de)."""
    modeller = ["dunku", "haftalik", "regresyon"]
    if orman_dahil and SKLEARN_VAR:
        modeller.append("orman")
    return modeller


def hazirla(veri, orman_dahil):
    """Modelleri veriyle egitir. Sorun yoksa "", varsa hata mesaji dondurur.
    Ayni veriyle daha once egitildiyse bastan egitmez (zaman kazanmak icin)."""
    if egitim["veri"] is not veri:           # "is not": bu baska bir liste mi?
        egitim["veri"] = veri
        egitim["orman"] = None

        # Tarih -> yuk sozlugu
        egitim["yukler"] = {}
        for kayit in veri:
            egitim["yukler"][kayit["tarih"]] = kayit["yuk"]

        # Regresyon: kayitlari 24 saat x 2 gun tipi = 48 gruba ayir
        sicakliklar = {}
        yukler = {}
        for kayit in veri:
            grup = (kayit["saat"], kayit["hafta_sonu"])
            if grup not in sicakliklar:      # bu grubu ilk kez goruyorsak bos liste ac
                sicakliklar[grup] = []
                yukler[grup] = []
            sicakliklar[grup].append(kayit["sicaklik"])
            yukler[grup].append(kayit["yuk"])

        # Her gruba en uygun parabolu numpy.polyfit bulur (en kucuk kareler yontemi)
        egitim["katsayilar"] = {}
        egitim["en_dusuk"] = {}
        egitim["en_yuksek"] = {}
        for grup in sicakliklar:
            if len(sicakliklar[grup]) >= 3:  # parabol icin en az 3 nokta gerekir
                egitim["katsayilar"][grup] = np.polyfit(sicakliklar[grup], yukler[grup], 2)  # 2: ikinci derece
                egitim["en_dusuk"][grup] = min(sicakliklar[grup])
                egitim["en_yuksek"][grup] = max(sicakliklar[grup])

    # Rastgele orman istendiyse ve henuz egitilmediyse egit
    if orman_dahil and SKLEARN_VAR and egitim["orman"] is None:
        X = []                               # her saat icin 4 bilgi (girdi)
        y = []                               # o saatin gercek yuku (cevap)
        for kayit in veri:
            bilgiler = orman_bilgileri(kayit)
            if bilgiler is not None:
                X.append(bilgiler)
                y.append(kayit["yuk"])
        if len(X) < 10:
            return metin("hata_orman_veri")
        egitim["orman"] = RandomForestRegressor(n_estimators=60, max_depth=14, random_state=0)  # 60 karar agaci
        egitim["orman"].fit(X, y)            # modeli ogren
    return ""
