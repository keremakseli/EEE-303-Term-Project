#!/bin/bash
# Mac icin tak-calistir uygulama uretir: Uygulamalar/Mac/Yük Tahmini.app (+ paylasmak icin zip)
# Kullanim (proje klasorunde):  bash paketle_mac.sh
# Gerekenler: .venv icinde requirements.txt paketleri ve pyinstaller (pip install pyinstaller)
set -e
cd "$(dirname "$0")"
AD="Yük Tahmini"                     # menu cubugunda ve Finder'da gorunen ad

# 1) ikon.png'den Mac simge dosyasi (ikon.icns) uret
rm -rf ikon.iconset
mkdir ikon.iconset
for boy in 16 32 128 256 512; do
    sips -z $boy $boy ikon.png --out ikon.iconset/icon_${boy}x${boy}.png > /dev/null
    sips -z $((boy * 2)) $((boy * 2)) ikon.png --out ikon.iconset/icon_${boy}x${boy}@2x.png > /dev/null
done
iconutil -c icns ikon.iconset -o ikon.icns
rm -rf ikon.iconset

# 2) Paketle. Dosya adi Turkce harfsiz (YukTahmini); imzalama araci "ü" iceren dosya adinda hata veriyor.
.venv/bin/pyinstaller --noconfirm --clean --windowed \
    --name YukTahmini \
    --icon ikon.icns \
    --osx-bundle-identifier com.yuktahmini.app \
    --add-data "ikon.png:." \
    --add-data "data:data" \
    main.py
APP=dist/YukTahmini.app

# 3) Gorunen adi "Yük Tahmini" yap, sonra yerel (ad-hoc) imza at: Apple Silicon imzasiz uygulamayi acmaz
/usr/libexec/PlistBuddy -c "Set :CFBundleName $AD" "$APP/Contents/Info.plist"
/usr/libexec/PlistBuddy -c "Set :CFBundleDisplayName $AD" "$APP/Contents/Info.plist"
xattr -cr "$APP"                      # iCloud/Finder'in ekledigi ek bilgileri temizle (imzayi bozuyor)
codesign --force --deep --sign - "$APP"
codesign --verify --deep --strict "$APP"

# 4) Uygulamalar/Mac klasorune "Yük Tahmini.app" adiyla koy ve zip'le
mkdir -p Uygulamalar/Mac
rm -rf "Uygulamalar/Mac/$AD.app" Uygulamalar/Mac/YukTahmini-Mac.zip
ditto "$APP" "Uygulamalar/Mac/$AD.app"
cd Uygulamalar/Mac
ditto -c -k --keepParent "$AD.app" YukTahmini-Mac.zip
echo "Hazir: Uygulamalar/Mac/$AD.app ve YukTahmini-Mac.zip"
