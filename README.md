# 🖼️ Bulk Image Resizer

Bir klasördeki tüm resimleri toplu olarak yeniden boyutlandırır,
sıkıştırır veya başka bir formata çevirir. Web sitesi için fotoğraf
optimizasyonu, e-posta eki boyutu küçültme, veya yüzlerce resmi tek
seferde işlemek için.

## Özellikler

- 📐 Genişlik, yükseklik veya "en uzun kenar" bazlı boyutlandırma
- ✂️ `--crop` ile tam kare/dikdörtgen kırpma (en-boy oranını koruyarak kenar kırpma)
- 🗜️ JPEG/WebP kalite ayarı ile sıkıştırma
- 🔄 Format dönüştürme (JPEG ↔ PNG ↔ WebP)
- 📁 Alt klasör desteği, klasör yapısını koruyarak işleme
- 🧭 EXIF rotasyon bilgisini otomatik uygulama (telefon fotoğrafları yan
  yatık görünmez)
- 🎨 RGBA (şeffaf) görsellerin JPEG'e dönüşümünü otomatik yönetme

## Kurulum

```bash
pip install -r requirements.txt
```

## Kullanım

```bash
# En uzun kenarı 1920px yap (oranı koru, sadece küçültür, büyütmez)
python resize.py ./fotograflar --max-size 1920 --output ./optimize

# Web için: 1080px + düşük kalite
python resize.py ./fotograflar --max-size 1080 --quality 80 --output ./web

# WebP'ye dönüştür (genelde JPEG'den %30 daha küçük)
python resize.py ./fotograflar --max-size 1920 --format webp --output ./webp

# Profil fotoğrafları için kare kırpma
python resize.py ./fotograflar --width 300 --height 300 --crop --output ./avatarlar

# Alt klasörleri de dahil et
python resize.py ./fotograflar --max-size 1920 --output ./optimize --recursive
```

| Parametre | Açıklama |
|---|---|
| `--width` | Hedef genişlik (piksel) |
| `--height` | Hedef yükseklik (piksel) |
| `--max-size` | En uzun kenarı bu boyuta küçült, oranı korur |
| `--crop` | `--width` + `--height` ile tam kırpma (en-boy oranı bozulmadan kenar kırpılır) |
| `--quality` | JPEG/WebP kalitesi, 1-100 (varsayılan: 85) |
| `--format` | Çıktı formatı: jpeg, png, webp |
| `--recursive`, `-r` | Alt klasörleri de işle |

## Örnek çıktı

```
4 resim bulundu, işleniyor...

[1/4] tatil_2024.jpg: 4032x3024 (3.2MB) -> 1920x1440 (412.8KB)
[2/4] aile_fotosu.jpg: 3840x2160 (2.8MB) -> 1920x1080 (380.1KB)

==================================================
Tamamlandı: 4 başarılı, 0 hata
Toplam boyut: 8.4MB -> 1.1MB (86.9% tasarruf)
```

## Nasıl çalışır?

[Pillow](https://pillow.readthedocs.io/) kütüphanesi kullanılır.
Boyutlandırma öncesi her resmin **EXIF rotasyon verisi** uygulanır —
bu, çoğu telefon kamerasının fotoğrafı her zaman "yatay" kaydetmesi
ama EXIF'te "90° döndürülmeli" notunu tutması nedeniyle gereklidir;
bu adım atlanırsa bazı fotoğraflar yan yatık çıkar.

JPEG formatı şeffaflık desteklemediğinden, RGBA (şeffaf) bir görsel
JPEG'e dönüştürülürken otomatik olarak RGB moduna çevrilir (şeffaf
alanlar beyaza düşer).

## Lisans

MIT


---

> Made in [discord.gg/codeshare](https://discord.gg/codeshare) · [astra-dev.com.tr](https://astra-dev.com.tr)
