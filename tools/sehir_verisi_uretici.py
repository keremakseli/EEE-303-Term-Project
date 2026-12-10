# Alti sehir icin 2024 yili saatlik, gercekci ama sahte (sentetik) yuk + sicaklik verisi.
# Her sehir: iklim (aylik ortalama sicaklik, gunluk salinim, hava sistemleri),
# yuk buyuklugu, sanayi payi (gun boyu sabit yuk), saat profili, isitma/klima hassasiyeti, tatiller.
import math, random, sys
from datetime import datetime, timedelta

GUN_ORTASI = [15, 46, 75, 106, 136, 167, 197, 228, 259, 289, 320, 350]  # ay ortalari (yilin gunu)

SEHIRLER = {
    # aylik sicaklik (Oca..Ara), gunluk salinim (kis, yaz), hava sapmasi, ortalama yuk MW, sanayi payi,
    # isitma esigi/MW per C, sogutma esigi/MW per C, hafta sonu carpani, saat profili, tatiller {(ay,gun): carpan}
    "londra": dict(
        sic=[5.6, 6.0, 8.2, 10.6, 14.0, 17.1, 19.2, 19.0, 16.2, 12.6, 8.6, 6.1], salinim=(2.5, 4.5), sapma=2.3,
        taban=4300, sanayi=0.12, isitma=(15.5, 95), sogutma=(21.0, 70), hafta_sonu=(0.90, 0.84),
        profil=[0.74, 0.70, 0.68, 0.67, 0.68, 0.73, 0.84, 0.97, 1.05, 1.07, 1.07, 1.06,
                1.05, 1.04, 1.03, 1.04, 1.08, 1.15, 1.17, 1.12, 1.05, 0.97, 0.88, 0.80],
        tatil={(1, 1): 0.80, (3, 29): 0.84, (4, 1): 0.86, (5, 6): 0.87, (5, 27): 0.87, (8, 26): 0.87,
               (12, 24): 0.88, (12, 25): 0.76, (12, 26): 0.80, (12, 31): 0.90}),
    "paris": dict(
        sic=[5.0, 5.9, 9.4, 12.2, 15.8, 19.2, 21.6, 21.2, 17.6, 13.2, 8.6, 5.6], salinim=(3.0, 5.0), sapma=2.5,
        taban=7600, sanayi=0.15, isitma=(15.0, 330), sogutma=(22.0, 160), hafta_sonu=(0.89, 0.82),
        profil=[0.80, 0.75, 0.72, 0.70, 0.70, 0.73, 0.83, 0.96, 1.04, 1.06, 1.06, 1.07,
                1.07, 1.04, 1.02, 1.01, 1.03, 1.08, 1.14, 1.16, 1.12, 1.06, 0.99, 0.90],
        tatil={(1, 1): 0.80, (4, 1): 0.86, (5, 1): 0.84, (5, 8): 0.86, (5, 9): 0.86, (5, 20): 0.87,
               (7, 14): 0.84, (8, 15): 0.82, (11, 1): 0.86, (11, 11): 0.87, (12, 25): 0.78}),
    "istanbul": dict(
        sic=[6.4, 6.6, 8.6, 12.6, 17.2, 22.0, 25.0, 25.2, 21.6, 17.0, 12.4, 8.4], salinim=(3.0, 4.5), sapma=2.0,
        taban=5800, sanayi=0.30, isitma=(14.0, 75), sogutma=(21.0, 400), hafta_sonu=(0.92, 0.82),
        profil=[0.80, 0.75, 0.72, 0.70, 0.70, 0.72, 0.79, 0.89, 0.98, 1.03, 1.05, 1.06,
                1.04, 1.04, 1.05, 1.05, 1.06, 1.08, 1.11, 1.14, 1.13, 1.08, 0.98, 0.88],
        tatil={(1, 1): 0.82, (4, 9): 0.90, (4, 10): 0.74, (4, 11): 0.72, (4, 12): 0.76, (4, 23): 0.86,
               (5, 1): 0.86, (5, 19): 0.87, (6, 15): 0.90, (6, 16): 0.72, (6, 17): 0.70, (6, 18): 0.72,
               (6, 19): 0.78, (7, 15): 0.87, (8, 30): 0.86, (10, 29): 0.84}),
    "new_york": dict(
        sic=[0.6, 1.8, 6.0, 11.8, 17.4, 22.6, 25.6, 25.0, 21.0, 14.8, 9.2, 3.6], salinim=(4.0, 5.0), sapma=3.4,
        taban=6100, sanayi=0.08, isitma=(13.0, 45), sogutma=(20.0, 330), hafta_sonu=(0.90, 0.86),
        profil=[0.80, 0.75, 0.72, 0.70, 0.70, 0.73, 0.80, 0.90, 0.98, 1.03, 1.06, 1.08,
                1.10, 1.12, 1.13, 1.14, 1.15, 1.15, 1.12, 1.09, 1.05, 0.99, 0.92, 0.85],
        tatil={(1, 1): 0.84, (1, 15): 0.92, (2, 19): 0.93, (5, 27): 0.86, (6, 19): 0.92, (7, 4): 0.82,
               (9, 2): 0.86, (11, 28): 0.82, (11, 29): 0.90, (12, 24): 0.88, (12, 25): 0.80}),
    "singapur": dict(
        sic=[26.6, 27.0, 27.6, 28.1, 28.6, 28.5, 28.1, 28.0, 27.8, 27.7, 27.1, 26.6], salinim=(2.8, 3.2), sapma=0.7,
        taban=6300, sanayi=0.40, isitma=(0.0, 0), sogutma=(26.0, 180), fabrika=(0.98, 0.96), hafta_sonu=(0.94, 0.90),
        profil=[0.88, 0.85, 0.83, 0.82, 0.82, 0.83, 0.87, 0.93, 0.99, 1.04, 1.07, 1.08,
                1.08, 1.09, 1.09, 1.08, 1.07, 1.05, 1.03, 1.03, 1.02, 0.99, 0.95, 0.91],
        tatil={(1, 1): 0.88, (2, 10): 0.82, (2, 11): 0.84, (2, 12): 0.86, (3, 29): 0.90, (4, 10): 0.88,
               (5, 1): 0.89, (5, 22): 0.90, (6, 17): 0.89, (8, 9): 0.86, (10, 31): 0.88, (12, 25): 0.86}),
    "pekin": dict(
        sic=[-3.1, 0.3, 7.0, 14.8, 21.0, 25.0, 27.0, 25.8, 21.0, 13.6, 5.0, -1.0], salinim=(5.0, 5.5), sapma=2.8,
        taban=14500, sanayi=0.35, isitma=(10.0, 230), sogutma=(22.0, 900), fabrika=(0.92, 0.88), hafta_sonu=(0.93, 0.88),
        profil=[0.83, 0.79, 0.77, 0.75, 0.75, 0.77, 0.84, 0.94, 1.03, 1.08, 1.10, 1.08,
                1.02, 1.03, 1.06, 1.07, 1.06, 1.07, 1.10, 1.12, 1.10, 1.04, 0.96, 0.88],
        tatil={(1, 1): 0.88, (2, 9): 0.80, (2, 10): 0.66, (2, 11): 0.66, (2, 12): 0.68, (2, 13): 0.70,
               (2, 14): 0.72, (2, 15): 0.75, (2, 16): 0.78, (2, 17): 0.82, (4, 4): 0.90, (4, 5): 0.88,
               (5, 1): 0.84, (5, 2): 0.84, (5, 3): 0.86, (6, 10): 0.90, (9, 16): 0.90, (9, 17): 0.88,
               (10, 1): 0.80, (10, 2): 0.80, (10, 3): 0.82, (10, 4): 0.84, (10, 5): 0.86, (10, 6): 0.88, (10, 7): 0.90}),
}


def aylik_sicaklik(aylar, gun_no):
    """Ay ortalarindaki sicakliklar arasinda dogrusal gecis; yil basi ve sonu birbirine baglanir."""
    x = [GUN_ORTASI[11] - 366] + GUN_ORTASI + [GUN_ORTASI[0] + 366]
    y = [aylar[11]] + aylar + [aylar[0]]
    for i in range(len(x) - 1):
        if x[i] <= gun_no < x[i + 1]:
            return y[i] + (y[i + 1] - y[i]) * (gun_no - x[i]) / (x[i + 1] - x[i])
    return y[-1]


def uret(ad, s, cikti):
    random.seed(sum(ord(h) for h in ad))  # her sehir icin sabit tohum: dosyalar hep ayni uretilir
    bas = datetime(2024, 1, 1)
    satirlar = ["tarih,sicaklik,yuk"]
    hava = 0.0
    gurultu = 0.0
    son24 = []
    yaz_ort = (sum(s["sic"][5:8]) / 3)
    kis_ort = (s["sic"][0] + s["sic"][1] + s["sic"][11]) / 3
    for gun in range(366):
        t0 = bas + timedelta(days=gun)
        gun_no = t0.timetuple().tm_yday
        hava = 0.8 * hava + random.gauss(0, s["sapma"] * 0.6)        # birkac gun suren hava sistemleri
        ort = aylik_sicaklik(s["sic"], gun_no) + hava
        yazlik = (aylik_sicaklik(s["sic"], gun_no) - kis_ort) / max(0.1, (yaz_ort - kis_ort))
        yazlik = min(1, max(0, yazlik))
        salinim = s["salinim"][0] + (s["salinim"][1] - s["salinim"][0]) * yazlik
        tatil = s["tatil"].get((t0.month, t0.day), 1.0)
        if ad == "paris" and t0.month == 8 and 5 <= t0.day <= 25:
            tatil *= 0.90                                             # Agustos tatili
        for saat in range(24):
            t = t0 + timedelta(hours=saat)
            sic = ort + salinim * math.sin(2 * math.pi * (saat - 9) / 24) + random.gauss(0, 0.4)
            son24.append(sic)
            son24 = son24[-24:]
            etkin = 0.6 * sum(son24) / len(son24) + 0.4 * sic          # binalarin isil ataleti
            # sanayi: gun boyu duz, hafta sonu/tatilde daha cok duser; geri kalan: saat profili
            sanayi = s["taban"] * s["sanayi"]
            diger = s["taban"] * (1 - s["sanayi"]) * s["profil"][saat]
            fabrika = s.get("fabrika", (0.80, 0.65))                   # fabrikalarin hafta sonu calisma orani
            if t.weekday() == 5:
                sanayi *= fabrika[0]; diger *= s["hafta_sonu"][0]
            elif t.weekday() == 6:
                sanayi *= fabrika[1]; diger *= s["hafta_sonu"][1]
            yuk = (sanayi + diger) * tatil * (1 + 0.015 * gun / 366)    # yillik kucuk buyume
            if etkin < s["isitma"][0]:
                yuk += s["isitma"][1] * (s["isitma"][0] - etkin) * (0.8 + 0.4 * (7 <= saat <= 22))
            if etkin > s["sogutma"][0]:
                yuk += s["sogutma"][1] * (etkin - s["sogutma"][0]) * (0.6 + 0.5 * (11 <= saat <= 20))
            gurultu = 0.85 * gurultu + random.gauss(0, s["taban"] * 0.008)
            yuk += gurultu
            satirlar.append(t.strftime("%Y-%m-%d %H:%M") + "," + str(round(sic, 1)) + "," + str(round(yuk, 1)))
    open(cikti, "w").write("\n".join(satirlar) + "\n")


klasor = sys.argv[1]
for ad in SEHIRLER:
    uret(ad, SEHIRLER[ad], klasor + "/" + ad + "_2024.csv")
    print(ad, "tamam")
