@echo off
REM Windows icin tak-calistir uygulama uretir: Uygulamalar\Windows\YukTahmini.exe
REM Kullanim: bu dosyaya cift tiklayin (bilgisayarda Python 3.10+ kurulu olmali, python.org).
cd /d "%~dp0"

REM 1) Sanal ortam ve gerekli paketler (ilk seferde birkac dakika surer)
if not exist .venv-win (
    python -m venv .venv-win
)
call .venv-win\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt pyinstaller

REM 2) Tek dosyalik .exe uret (Python, kutuphaneler, ikon ve ornek veriler icine gomulur)
pyinstaller --noconfirm --clean --onefile --windowed ^
    --name YukTahmini ^
    --icon ikon.ico ^
    --add-data "ikon.png;." ^
    --add-data "data;data" ^
    main.py

REM 3) Hazir uygulamayi Uygulamalar\Windows klasorune kopyala
if not exist Uygulamalar\Windows mkdir Uygulamalar\Windows
copy /Y dist\YukTahmini.exe Uygulamalar\Windows\YukTahmini.exe
echo.
echo Hazir: Uygulamalar\Windows\YukTahmini.exe
pause
