"""
Bulk Image Resizer
====================
Bir klasördeki tüm resimleri toplu olarak yeniden boyutlandırır,
sıkıştırır veya başka bir formata çevirir. Web sitesi için fotoğrafları
optimize etmek, e-posta eki boyutunu küçültmek veya bir klasördeki
yüzlerce resmi tek seferde işlemek için kullanışlıdır.

Kullanım:
    python resize.py ./fotograflar --width 1920 --output ./optimize
    python resize.py ./fotograflar --max-size 1080 --quality 80 --output ./web
    python resize.py ./fotograflar --format webp --output ./webp_versiyonu
    python resize.py ./fotograflar --width 300 --height 300 --crop --output ./kareler

Gereksinimler:
    pip install Pillow
"""

import argparse
import sys
from pathlib import Path

from PIL import Image, ImageOps

SUPPORTED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".tiff", ".webp", ".gif"}


def find_images(directory: Path, recursive: bool) -> list:
    pattern = "**/*" if recursive else "*"
    files = []
    for path in directory.glob(pattern):
        if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS:
            files.append(path)
    return files


def calculate_new_size(original_size: tuple, args) -> tuple:
    orig_w, orig_h = original_size

    if args.width and args.height:
        return (args.width, args.height)

    if args.width:
        ratio = args.width / orig_w
        return (args.width, round(orig_h * ratio))

    if args.height:
        ratio = args.height / orig_h
        return (round(orig_w * ratio), args.height)

    if args.max_size:
        if orig_w >= orig_h:
            ratio = args.max_size / orig_w
        else:
            ratio = args.max_size / orig_h
        if ratio >= 1:
            return (orig_w, orig_h)  # Büyütme yapma, sadece küçültme
        return (round(orig_w * ratio), round(orig_h * ratio))

    return (orig_w, orig_h)


def process_image(path: Path, output_dir: Path, args, base_dir: Path) -> dict:
    try:
        with Image.open(path) as img:
            original_size = img.size
            original_bytes = path.stat().st_size

            # EXIF rotasyon bilgisini uygula (telefon fotoğrafları genelde
            # yan yatık kaydedilir, EXIF'te "düz görünmesi gerekir" bilgisi olur)
            img = ImageOps.exif_transpose(img)

            new_size = calculate_new_size(original_size, args)

            if args.crop and args.width and args.height:
                img = ImageOps.fit(img, new_size, Image.LANCZOS)
            else:
                img = img.resize(new_size, Image.LANCZOS)

            # Çıktı yolunu, klasör yapısını koruyarak oluştur
            relative_path = path.relative_to(base_dir)
            output_format = args.format.upper() if args.format else img.format
            new_suffix = f".{args.format.lower()}" if args.format else path.suffix
            output_path = output_dir / relative_path.with_suffix(new_suffix)
            output_path.parent.mkdir(parents=True, exist_ok=True)

            save_kwargs = {}
            if output_format in ("JPEG", "JPG", "WEBP"):
                save_kwargs["quality"] = args.quality
                save_kwargs["optimize"] = True
                if output_format == "JPG":
                    output_format = "JPEG"

            # JPEG, RGBA (şeffaflık) desteklemez, RGB'ye çevirmek gerekir
            if output_format == "JPEG" and img.mode in ("RGBA", "P"):
                img = img.convert("RGB")

            img.save(output_path, format=output_format, **save_kwargs)

            new_bytes = output_path.stat().st_size
            return {
                "path": path, "output": output_path, "ok": True,
                "original_size": original_size, "new_size": new_size,
                "original_bytes": original_bytes, "new_bytes": new_bytes,
            }
    except Exception as e:
        return {"path": path, "ok": False, "error": str(e)}


def format_size(num_bytes: int) -> str:
    for unit in ["B", "KB", "MB"]:
        if num_bytes < 1024:
            return f"{num_bytes:.1f}{unit}"
        num_bytes /= 1024
    return f"{num_bytes:.1f}GB"


def main():
    parser = argparse.ArgumentParser(description="Toplu resim boyutlandırma/sıkıştırma aracı")
    parser.add_argument("directory", help="İşlenecek resimlerin bulunduğu klasör")
    parser.add_argument("--output", required=True, help="Çıktı klasörü")
    parser.add_argument("--width", type=int, help="Hedef genişlik (piksel)")
    parser.add_argument("--height", type=int, help="Hedef yükseklik (piksel)")
    parser.add_argument("--max-size", type=int, help="En uzun kenarı bu boyuta küçült (oranı korur)")
    parser.add_argument("--crop", action="store_true", help="--width ve --height ile tam kırpma yap (en-boy oranı bozulmaz, kenarlar kırpılır)")
    parser.add_argument("--quality", type=int, default=85, help="JPEG/WebP kalitesi (1-100, varsayılan: 85)")
    parser.add_argument("--format", choices=["jpeg", "jpg", "png", "webp"], help="Çıktı formatı (verilmezse orijinal format korunur)")
    parser.add_argument("--recursive", "-r", action="store_true", help="Alt klasörleri de işle")
    args = parser.parse_args()

    if not any([args.width, args.height, args.max_size]):
        print("Hata: En az --width, --height veya --max-size belirtmelisiniz.")
        sys.exit(1)

    input_dir = Path(args.directory)
    output_dir = Path(args.output)

    if not input_dir.is_dir():
        print(f"Hata: '{args.directory}' bir klasör değil.")
        sys.exit(1)

    images = find_images(input_dir, args.recursive)
    if not images:
        print("İşlenecek resim bulunamadı.")
        return

    print(f"{len(images)} resim bulundu, işleniyor...\n")

    total_original = 0
    total_new = 0
    success_count = 0
    error_count = 0

    for i, path in enumerate(images, 1):
        result = process_image(path, output_dir, args, input_dir)
        if result["ok"]:
            success_count += 1
            total_original += result["original_bytes"]
            total_new += result["new_bytes"]
            orig_w, orig_h = result["original_size"]
            new_w, new_h = result["new_size"]
            print(
                f"[{i}/{len(images)}] {path.name}: "
                f"{orig_w}x{orig_h} ({format_size(result['original_bytes'])}) -> "
                f"{new_w}x{new_h} ({format_size(result['new_bytes'])})"
            )
        else:
            error_count += 1
            print(f"[{i}/{len(images)}] HATA: {path.name} -> {result['error']}")

    print(f"\n{'=' * 50}")
    print(f"Tamamlandı: {success_count} başarılı, {error_count} hata")
    if total_original > 0:
        savings_pct = (1 - total_new / total_original) * 100
        print(f"Toplam boyut: {format_size(total_original)} -> {format_size(total_new)} ({savings_pct:.1f}% tasarruf)")


if __name__ == "__main__":
    main()
