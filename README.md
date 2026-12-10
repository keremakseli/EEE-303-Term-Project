# EEE 303 Term Project

**Elektrik Yük Tahmin Aracı / Electric Load Forecasting Tool**

[Türkçe](#türkçe) · [English](#english)

---

## Türkçe

### Proje hakkında

EEE 303 dersi dönem projesi olarak hazırladığımız bu uygulama, saatlik elektrik tüketimini (yük, MW)
geçmiş veri, günün saati, gün tipi ve sıcaklık bilgisini kullanarak tahmin ediyor. Kısa vadeli yük
tahmini (short-term load forecasting) şebeke işletmesinde yaygın bir problem: elektrik büyük ölçekte
depolanamadığı için üretimin bir sonraki günün tüketimine göre planlanması gerekiyor.

Uygulama Python ile yazıldı, arayüz için Tkinter, grafikler için Matplotlib kullanıldı.

### Özellikler

- **Veri:** Sentetik veri üretme veya CSV dosyası yükleme. Bozuk satırlar atlanıp sayısı gösteriliyor.
- **Keşif:** Günlük yük profili, sıcaklık–yük ilişkisi, gün bazında ortalama ve yıllık seyir grafikleri.
  Her grafiğin altındaki açıklama veriden hesaplanıyor.
- **Tahmin:** Verinin bittiği andan sonraki 24 saatten biri için tarih, saat ve sıcaklık girilerek
  dört modelin tahmini karşılaştırılıyor.
- **Rapor:** Seçilen veriden 3 sayfalık bir PDF rapor oluşturuluyor.
- Türkçe / İngilizce arayüz.

### Modeller

| Model | Yöntem |
|---|---|
| Dünün tekrarı (persistence) | 24 saat önceki yük |
| Haftalık profil | Son 4 haftada aynı gün ve saatin ortalaması |
| Sıcaklık regresyonu | Her (saat, hafta içi/sonu) grubu için `yük = a·T² + b·T + c` eğrisi (`numpy.polyfit`) |
| Rastgele orman (random forest) | scikit-learn; girdiler: saat, gün, sıcaklık, 24 saat önceki yük |

### Kurulum ve çalıştırma

Python 3.10 veya üstü gerekiyor.

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

`scikit-learn` yüklü değilse uygulama yine çalışır, yalnızca rastgele orman modeli kapalı olur.

Python kurulu olmayan bilgisayarlar için tek dosyalık uygulama üretilebilir:
macOS'ta `bash paketle_mac.sh`, Windows'ta `paketle_windows.bat` (PyInstaller kullanır).
Depoya her gönderimde GitHub Actions iki uygulamayı da derliyor (Actions sekmesi → son çalışma → Artifacts).

### Veri biçimi

```
tarih,sicaklik,yuk
2024-01-01 00:00,1.5,31428.5
```

Noktalı virgül ile ayrılmış ve ondalık virgül kullanan dosyalar da okunuyor (`1,5`).

`data/` klasöründeki dosyalar:

| Dosya | Açıklama |
|---|---|
| `yuk_verisi_2024.csv` | 2024 yılı. Sıcaklık gerçek (Open-Meteo), yük bu sıcaklıkla üretilmiş sentetik veri |
| `sicaklik_2024_turkiye.csv` | 2024 saatlik sıcaklık; İstanbul, Ankara ve İzmir'in nüfus ağırlıklı ortalaması |
| `sehirler/` | Londra, Paris, İstanbul, New York, Singapur ve Pekin için test amaçlı sentetik veri |
| `ornek_veri.csv` | 365 günlük örnek veri |
| `bozuk_ornek.csv`, `yanlis_sutun.csv`, `bos.csv` | Hata kontrolünü denemek için hatalı dosyalar |

Şehir verileri gerçek ölçüm değildir; her şehrin iklimi, sanayi payı ve resmi tatilleri dikkate
alınarak üretildi. Üretmek için kullanılan betik `tools/sehir_verisi_uretici.py`.

### Dosya yapısı

```
main.py       arayüz (5 sayfa: Veri, Keşif, Tahmin, Rehber, Rapor)
data.py       sentetik veri, CSV okuma/yazma, veri özeti
models.py     tahmin modelleri
plots.py      grafikler
rapor.py      PDF rapor
utils.py      girdi kontrolü, sayı ve tarih biçimlendirme
metinler.py   Türkçe / İngilizce arayüz metinleri
```

### Sınırlılıklar

- Tahmin yalnızca verinin bitiminden sonraki 24 saat için yapılabiliyor; modeller dünün ve geçen
  haftaların verisine ihtiyaç duyuyor.
- Sıcaklık tahmini uygulamanın içinde yok, kullanıcı tarafından giriliyor.
- Sentetik verilerde regresyon modelinin iyi sonuç vermesi beklenen bir durum, çünkü veri zaten
  sıcaklığa bağlı bir formülle üretiliyor.

---

## English

### About

This application was developed as our term project for the EEE 303 course. It forecasts hourly
electricity consumption (load, MW) using past data, hour of day, day type and temperature.
Short-term load forecasting is a common problem in power system operation: since electricity cannot
be stored on a large scale, generation has to be planned according to the next day's demand.

The application is written in Python, using Tkinter for the interface and Matplotlib for the charts.

### Features

- **Data:** Generate synthetic data or load a CSV file. Invalid rows are skipped and counted.
- **Explore:** Daily load profile, temperature–load relationship, average by weekday and yearly trend.
  The text under each chart is computed from the data.
- **Forecast:** Enter a date, hour and temperature for one of the 24 hours after the data ends and
  compare the forecasts of four models.
- **Report:** Export a 3-page PDF report of the loaded data.
- Turkish / English interface.

### Models

| Model | Method |
|---|---|
| Persistence | Load 24 hours earlier |
| Weekly profile | Average of the same weekday and hour over the last 4 weeks |
| Temperature regression | A curve `load = a·T² + b·T + c` for each (hour, weekday/weekend) group (`numpy.polyfit`) |
| Random forest | scikit-learn; inputs: hour, weekday, temperature, load 24 hours earlier |

### Setup

Python 3.10 or newer is required.

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

If `scikit-learn` is not installed, the application still runs with the random forest model disabled.

A standalone application can be built for computers without Python: `bash paketle_mac.sh` on macOS,
`paketle_windows.bat` on Windows (uses PyInstaller). GitHub Actions also builds both on every push
(Actions tab → latest run → Artifacts).

### Data format

```
tarih,sicaklik,yuk
2024-01-01 00:00,1.5,31428.5
```

(`tarih` = date, `sicaklik` = temperature in °C, `yuk` = load in MW.) Semicolon-separated files with
decimal commas (`1,5`) are also supported.

Files in `data/`:

| File | Description |
|---|---|
| `yuk_verisi_2024.csv` | Year 2024. Real temperature (Open-Meteo), synthetic load generated from it |
| `sicaklik_2024_turkiye.csv` | Hourly 2024 temperature; population-weighted average of Istanbul, Ankara and Izmir |
| `sehirler/` | Synthetic test data for London, Paris, Istanbul, New York, Singapore and Beijing |
| `ornek_veri.csv` | 365-day sample data |
| `bozuk_ornek.csv`, `yanlis_sutun.csv`, `bos.csv` | Invalid files for testing input validation |

The city files are not real measurements; they were generated considering each city's climate,
industrial share and public holidays. The generator script is `tools/sehir_verisi_uretici.py`.

### Limitations

- Forecasts can only be made for the 24 hours after the data ends, since the models need data from
  the previous day and weeks.
- Temperature is entered by the user; the application does not forecast it.
- The regression model is expected to perform well on synthetic data, because that data is generated
  from a temperature-based formula.

---

Temperature data: [Open-Meteo Historical Weather API](https://open-meteo.com/) (CC BY 4.0).
